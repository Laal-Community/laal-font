"""Build the Laal font: Vazirmatn's letters plus OpenType rules that draw a line under misspelt words.

    python build_font.py            # fonts/Laal-Regular.ttf and .woff2

How it works
  * Every letter glyph g gets two twins: g.e (red line under it) and g.a (blue line under it). Each twin is a
    composite of g and a bar as wide as g, and a COLR layer list paints the bar red or blue where colour fonts
    work (elsewhere the bar takes the text colour).
  * The `calt` feature gets lookups that swap a word's glyphs for their red twins when the whole word, with no
    letter before or after it, is a known misspelling (rules/words.tsv), and for the loose «می»/«نمی» and «ها»,
    «های», «هایی», «ترین» written as separate words (a missing half-space). Arabic «ي» and «ك» get the blue twin.
  * The words' glyphs are found by shaping each word with HarfBuzz on the base font, so the rules see exactly
    the glyphs the font produces (initial, medial and final forms, ligatures). The text itself never changes.
"""
import pathlib, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.colorLib.builder import buildCOLR, buildCPAL

ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT / "base/Vazirmatn-Regular.ttf"
OUT = ROOT / "fonts"
FAMILY = "Laal"
RED, BLUE = (0.90, 0.11, 0.14, 1.0), (0.10, 0.45, 0.95, 1.0)
ZWNJ = "\u200c"
ARABIC = range(0x0600, 0x0700)


def load_rules():
    rows = []
    for line in (ROOT / "rules/words.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            wrong, right, kind = line.split("\t")
            rows.append((wrong, right, kind))
    return rows


class Shaper:
    def __init__(self, path):
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def glyphs(self, text):
        """Glyph names in logical order, as GSUB sees them after the base font's own features."""
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        b.flags = hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES
        hb.shape(self.font, b, {})
        names = [self.font.glyph_to_string(i.codepoint) for i in b.glyph_infos]
        return names[::-1] if b.direction == "rtl" else names


def merge_gsub(font, fea_text):
    """Compile our feature code on its own and append its lookups and its calt to the base font's GSUB."""
    import copy, io
    from fontTools.ttLib.tables import otTables as ot
    tmp = TTFont()
    tmp.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(tmp, fea_text, tables=["GSUB"])
    new = tmp["GSUB"].table
    base = font["GSUB"].table
    offset = len(base.LookupList.Lookup)
    for lk in new.LookupList.Lookup:
        for st in lk.SubTable:
            sub = st.ExtSubTable if lk.LookupType == 7 else st
            for attr in ("SubstLookupRecord",):
                for rs in ("ChainSubRuleSet", "ChainSubClassSet"):
                    for rset in getattr(sub, rs, None) or []:
                        if rset is None:
                            continue
                        for rule in getattr(rset, "ChainSubRule", None) or getattr(rset, "ChainSubClassRule", None) or []:
                            for rec in rule.SubstLookupRecord:
                                rec.LookupListIndex += offset
                for rec in getattr(sub, attr, None) or []:
                    rec.LookupListIndex += offset
        base.LookupList.Lookup.append(lk)
    base.LookupList.LookupCount = len(base.LookupList.Lookup)
    # The calt feature of the new table points at our lookups (shifted).
    ours = [fr for fr in new.FeatureList.FeatureRecord if fr.FeatureTag == "calt"][0]
    indices = [i + offset for i in ours.Feature.LookupListIndex]
    # Add them to every calt feature used by the Arabic script, or make a new calt feature for it.
    arab = [sr for sr in base.ScriptList.ScriptRecord if sr.ScriptTag == "arab"][0].Script
    langsys = [arab.DefaultLangSys] + [r.LangSys for r in arab.LangSysRecord]
    done = set()
    for ls in langsys:
        if ls is None:
            continue
        calts = [i for i in ls.FeatureIndex if base.FeatureList.FeatureRecord[i].FeatureTag == "calt"]
        if calts:
            for i in calts:
                if i not in done:
                    base.FeatureList.FeatureRecord[i].Feature.LookupListIndex.extend(indices)
                    base.FeatureList.FeatureRecord[i].Feature.LookupCount = len(base.FeatureList.FeatureRecord[i].Feature.LookupListIndex)
                    done.add(i)
        else:
            fr = ot.FeatureRecord(); fr.FeatureTag = "calt"; fr.Feature = ot.Feature()
            fr.Feature.FeatureParams = None; fr.Feature.LookupListIndex = list(indices); fr.Feature.LookupCount = len(indices)
            base.FeatureList.FeatureRecord.append(fr); base.FeatureList.FeatureCount += 1
            ls.FeatureIndex.append(len(base.FeatureList.FeatureRecord) - 1); ls.FeatureCount = len(ls.FeatureIndex)
    # Feature records must stay sorted by tag; re-sort and remap indices.
    recs = base.FeatureList.FeatureRecord
    order = sorted(range(len(recs)), key=lambda i: recs[i].FeatureTag)
    remap = {old: new_i for new_i, old in enumerate(order)}
    base.FeatureList.FeatureRecord = [recs[i] for i in order]
    for sr in base.ScriptList.ScriptRecord:
        for ls in [sr.Script.DefaultLangSys] + [r.LangSys for r in sr.Script.LangSysRecord]:
            if ls is not None:
                ls.FeatureIndex = sorted(remap[i] for i in ls.FeatureIndex)
                if ls.ReqFeatureIndex != 0xFFFF:
                    ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]


def main():
    font = TTFont(BASE)
    order = font.getGlyphOrder()
    glyf, hmtx = font["glyf"], font["hmtx"]
    cmap = font.getBestCmap()
    sh = Shaper(BASE)
    zwnj_glyph = cmap.get(0x200C)

    # Letter glyphs: everything Arabic-script the font can produce (cmap targets plus their positional forms).
    letters = {cmap[c] for c in cmap if c in ARABIC and chr(c).isalpha()}
    for name in order:
        if name.startswith(("uniFB", "uniFC", "uniFD", "uniFE")) or name.split(".")[0] in letters:
            letters.add(name)
    letters = {g for g in letters if glyf[g].numberOfContours != 0}

    # Words to mark, as glyph sequences.
    seqs = {}
    for wrong, _right, _kind in load_rules():
        gs = sh.glyphs(wrong)
        if gs and all(g in letters or g in (zwnj_glyph, "space") for g in gs):
            seqs[tuple(gs)] = True
    print("words:", len(seqs))

    # Loose prefixes and suffixes: their glyphs next to a space, shaped in context.
    prefix_seqs, suffix_seqs = set(), set()
    for pre in ("می", "نمی"):
        for nxt in "رخبکگت":
            gs = sh.glyphs(f"{pre} {nxt}")
            prefix_seqs.add(tuple(gs[: gs.index("space")]))
    for suf in ("ها", "های", "هایی", "ترین"):
        for prev in "بنر":
            gs = sh.glyphs(f"{prev} {suf}")
            suffix_seqs.add(tuple(gs[gs.index("space") + 1:]))

    arabic_yk = {g for t in ("بيب", "ي", "بي", "كك", "ك", "بك", "يب") for g in sh.glyphs(t) if g in letters}
    arabic_yk = {g for g in arabic_yk if g not in {x for t in ("بیب", "ی", "بی", "کک", "ک", "بک", "یب") for x in sh.glyphs(t)}}

    yk_roots = {g.split(".")[0] for g in arabic_yk}
    arabic_yk = {g for g in letters if g.split(".")[0] in yk_roots}
    marked = set(g for s in seqs for g in s if g != zwnj_glyph) | {g for s in prefix_seqs | suffix_seqs for g in s} | {"space"}
    blue = set(arabic_yk)

    # Bars, one per advance width, below the deepest descender.
    desc = font["hhea"].descent
    y1, y0 = desc + 60, desc - 10
    bars = {}
    def bar(width):
        name = f"laal.bar{width}"
        if name not in bars:
            g = Glyph()
            g.coordinates = GlyphCoordinates([(0, y0), (0, y1), (width, y1), (width, y0)])
            g.endPtsOfContours = [3]
            g.flags = bytearray([1, 1, 1, 1])
            g.numberOfContours = 1
            g.program = Program(); g.program.fromBytecode(b"")
            bars[name] = g
            glyf.glyphs[name] = g
            hmtx.metrics[name] = (0, 0)
            order.append(name)
        return name

    def twin(g, suffix):
        name = f"{g}.{suffix}"
        adv, lsb = hmtx.metrics[g]
        b = bar(max(adv, 1))
        comp = Glyph()
        comp.numberOfContours = -1
        c1, c2 = GlyphComponent(), GlyphComponent()
        c1.glyphName, c1.x, c1.y, c1.flags = g, 0, 0, 0x4  # ROUND_XY_TO_GRID
        c2.glyphName, c2.x, c2.y, c2.flags = b, 0, 0, 0x4
        comp.components = [c1, c2]
        glyf.glyphs[name] = comp
        hmtx.metrics[name] = (adv, lsb)
        order.append(name)
        return name

    red_map = {g: twin(g, "e") for g in sorted(marked)}
    blue_map = {g: twin(g, "a") for g in sorted(blue)}
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    for t in list(red_map.values()) + list(blue_map.values()):
        glyf[t].recalcBounds(glyf)

    # GDEF: twins keep their letter's class (so marks and ligatures behave).
    gdef = font["GDEF"].table
    if gdef.GlyphClassDef:
        cd = gdef.GlyphClassDef.classDefs
        for src, dst in list(red_map.items()) + list(blue_map.items()):
            if src in cd:
                cd[dst] = cd[src]

    # Feature code.
    def cls(names):
        return "[" + " ".join(sorted(names)) + "]"
    L = "@LAAL_L"
    fea = [f"{L} = {cls(letters)};"]
    fea.append("lookup LAAL_E {\n" + "\n".join(f"  sub {g} by {t};" for g, t in red_map.items()) + "\n} LAAL_E;")
    fea.append("lookup LAAL_A {\n" + "\n".join(f"  sub {g} by {t};" for g, t in blue_map.items()) + "\n} LAAL_A;")

    def marked_seq(seq):
        return " ".join(f"{g}' lookup LAAL_E" if g in red_map else f"{g}'" for g in seq)
    def plain(seq):
        return " ".join(f"{g}'" for g in seq)

    words = ["lookup LAAL_WORDS useExtension {"]
    for n, seq in enumerate(sorted(seqs, key=len, reverse=True)):
        if n and n % 300 == 0:
            words.append("  subtable;")
        words.append(f"  ignore sub {L} {plain(seq)}, {plain(seq)} {L};")
        words.append(f"  sub {marked_seq(seq)};")
    words.append("} LAAL_WORDS;")
    fea.append("\n".join(words))

    loose = ["lookup LAAL_LOOSE {"]
    for seq in sorted(prefix_seqs, key=len, reverse=True):
        loose.append(f"  ignore sub {L} {plain(seq)};")
        loose.append(f"  sub {marked_seq(seq)} space' lookup LAAL_E {L};")
    for seq in sorted(suffix_seqs, key=len, reverse=True):
        loose.append(f"  ignore sub {plain(seq)} {L};")
        loose.append(f"  sub {L} space' lookup LAAL_E {marked_seq(seq)};")
    loose.append("} LAAL_LOOSE;")
    fea.append("\n".join(loose))
    fea.append(f"lookup LAAL_BLUE {{\n  sub {cls(blue_map)} by {cls(blue_map.values())};\n}} LAAL_BLUE;")
    fea.append("feature calt {\n  script arab;\n  lookup LAAL_LOOSE;\n  lookup LAAL_WORDS;\n  lookup LAAL_BLUE;\n} calt;")
    fea_text = "\n\n".join(fea)
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build/laal.fea").write_text(fea_text, encoding="utf-8")
    merge_gsub(font, fea_text)

    # Colour: COLR layers paint the bar red or blue under the letter.
    layers = {}
    for src, t in red_map.items():
        layers[t] = [(src, 0xFFFF), (glyf[t].components[1].glyphName, 0)]
    for src, t in blue_map.items():
        layers[t] = [(src, 0xFFFF), (glyf[t].components[1].glyphName, 1)]
    font["COLR"] = buildCOLR(layers, version=0)
    font["CPAL"] = buildCPAL([[RED, BLUE]])

    # Names.
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 3, 4, 6, 16, 17, 21, 22):
            name.removeNames(nameID=rec.nameID)
    version = (ROOT / "VERSION").read_text().strip()
    for nid, val in {1: FAMILY, 2: "Regular", 3: f"{FAMILY}-Regular;{version}", 4: f"{FAMILY} Regular",
                     5: f"Version {version}", 6: f"{FAMILY}-Regular",
                     0: "Copyright 2015 The Vazirmatn Project Authors (https://github.com/rastikerdar/vazirmatn); "
                        "Laal rules copyright 2026 Laal Community (https://github.com/Laal-Community)",
                     8: "Laal Community", 9: "Laal Community; letters by Saber Rastikerdar (Vazirmatn)",
                     11: "https://github.com/Laal-Community/laal-font",
                     13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
                     14: "https://openfontlicense.org"}.items():
        name.setName(val, nid, 3, 1, 0x409)
    major, minor = version.split(".")[:2]
    font["head"].fontRevision = float(f"{major}.{minor}")

    OUT.mkdir(exist_ok=True)
    font.save(OUT / f"{FAMILY}-Regular.ttf")
    font.flavor = "woff2"
    font.save(OUT / f"{FAMILY}-Regular.woff2")
    for f in OUT.iterdir():
        print(f.name, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    sys.exit(main())
