"""Build the Laal font: Vazirmatn's letters plus OpenType rules that draw a line under misspelt words.

    python build_font.py            # fonts/Laal-Regular.ttf and .woff2: every rule in rules/words.tsv
    python build_font.py --lite 60000   # fonts/LaalLite-Regular.*: family "Laal Lite", the first 60,000 rules
                                        # (curated and observed mistakes come first), for slow connections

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
import copy, pathlib, sys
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


def load_rules(limit=None):
    rows = []
    for line in (ROOT / "rules/words.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            wrong, right, kind = line.split("\t")
            rows.append((wrong, right, kind))
    return rows[:limit]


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
    from fontTools.feaLib.builder import Builder
    builder = Builder(tmp, io.StringIO(fea_text))
    builder.build(tables=["GSUB"])
    names = {name: lk.lookup_index for name, lk in builder.named_lookups_.items()}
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
    return names


def build_words_lookup(font, rules, to_e_index):
    from fontTools.ttLib.tables import otTables as ot
    LIMIT = 48000
    by_first = {}
    for seq, recs in rules:
        by_first.setdefault(seq[0], []).append((seq, recs))
    gid = font.getReverseGlyphMap()
    chunks = []  # (first glyph, rules) with each chunk under LIMIT bytes
    for g in sorted(by_first, key=lambda n: gid[n]):
        rs = sorted(by_first[g], key=lambda r: r[0])
        part, sz = [], 0
        for seq, recs in rs:
            rsz = 2 + 4 + 2 * (len(seq) - 1) + 4 * len(recs)
            if part and sz + rsz > LIMIT - 64:
                chunks.append((g, part)); part, sz = [], 0
            part.append((seq, recs)); sz += rsz
        if part:
            chunks.append((g, part))
    # Pack chunks into subtables; a glyph appears once per subtable (Coverage must be unique and sorted).
    lookup_subs = []
    open_subs = []  # list of [size, {glyph: rules}]
    for g, part in chunks:
        sz = sum(2 + 4 + 2 * (len(s) - 1) + 4 * len(r) for s, r in part) + 8
        for sub in open_subs:
            if g not in sub[1] and sub[0] + sz <= LIMIT:
                sub[1][g] = part; sub[0] += sz; break
        else:
            open_subs.append([sz + 16, {g: part}])
    for _sz, groups in open_subs:
        st = ot.ContextSubst(); st.Format = 1
        st.Coverage = ot.Coverage(); st.Coverage.glyphs = sorted(groups, key=lambda n: gid[n])
        st.SubRuleSet = []
        for g in st.Coverage.glyphs:
            rset = ot.SubRuleSet(); rset.SubRule = []
            for seq, recs in groups[g]:
                r = ot.SubRule(); r.GlyphCount = len(seq); r.Input = list(seq[1:]); r.SubstLookupRecord = []
                for i in recs:
                    rec = ot.SubstLookupRecord(); rec.SequenceIndex = i; rec.LookupListIndex = to_e_index
                    r.SubstLookupRecord.append(rec)
                r.SubstCount = len(recs)
                rset.SubRule.append(r)
            rset.SubRuleCount = len(rset.SubRule)
            st.SubRuleSet.append(rset)
        st.SubRuleSetCount = len(st.SubRuleSet)
        ext = ot.ExtensionSubst(); ext.Format = 1; ext.ExtensionLookupType = 5; ext.ExtSubTable = st
        lookup_subs.append(ext)
    lk = ot.Lookup(); lk.LookupType = 7; lk.LookupFlag = 0; lk.SubTable = lookup_subs; lk.SubTableCount = len(lookup_subs)
    return lk


def main():
    global FAMILY
    limit = None
    if "--lite" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--lite") + 1])
        FAMILY = "Laal Lite"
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

    # Words to mark, as glyph sequences. A letter at the start of a word gets the marker .s, at its end .f, and
    # a one-letter word .i; the rules are written with those markers (see the lookups below).
    seqs = set()
    for wrong, _right, _kind in load_rules(limit):
        gs = sh.glyphs(wrong)
        if gs and gs[0] in letters and gs[-1] in letters and all(g in letters or g in (zwnj_glyph, "space") for g in gs):
            seqs.add(tuple(gs))
    print("words:", len(seqs))

    def marked_form(gs):
        out = []
        for i, g in enumerate(gs):
            if g not in letters:
                out.append(g); continue
            # HarfBuzz skips a half-space (a default ignorable) when it looks at a glyph's neighbours, so a
            # half-space does not end a word here.
            prev = [x for x in gs[:i] if x != zwnj_glyph]
            nxt = [x for x in gs[i + 1:] if x != zwnj_glyph]
            st = not prev or prev[-1] not in letters
            en = not nxt or nxt[0] not in letters
            out.append(g + (".i" if st and en else ".s" if st else ".f" if en else ""))
        return out
    S, F, I = set(), set(), set()
    for gs in seqs:
        for m in marked_form(gs):
            base, _, suf = m.rpartition(".") if m.endswith((".s", ".f", ".i")) else (m, "", "")
            {"s": S, "f": F, "i": I}.get(suf, set()).add(base)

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

    def twin(g, suffix, with_bar=True):
        name = f"{g}.{suffix}"
        adv, lsb = hmtx.metrics[g]
        comp = Glyph()
        comp.numberOfContours = -1
        if glyf[g].isComposite():
            # Copy g's own components rather than nesting g: Google Fonts asks for no nested components.
            comp.components = [copy.deepcopy(c) for c in glyf[g].components]
            for c in comp.components:
                c.flags &= ~0x200  # USE_MY_METRICS: the twin keeps g's advance through hmtx
        else:
            c1 = GlyphComponent()
            c1.glyphName, c1.x, c1.y, c1.flags = g, 0, 0, 0x4  # ROUND_XY_TO_GRID
            comp.components = [c1]
        if with_bar:
            c2 = GlyphComponent()
            c2.glyphName, c2.x, c2.y, c2.flags = bar(max(adv, 1)), 0, 0, 0x4
            comp.components.append(c2)
        glyf.glyphs[name] = comp
        hmtx.metrics[name] = (adv, lsb)
        order.append(name)
        return name

    red_map = {g: twin(g, "e") for g in sorted(marked)}
    blue_map = {g: twin(g, "a") for g in sorted(blue)}
    # Invisible markers: the same letter, used only while the rules run and turned back before positioning.
    s_map = {g: twin(g, "s", False) for g in sorted(S | I)}
    f_map = {g: twin(g, "f", False) for g in sorted(F)}
    i_map = {g: twin(g, "i", False) for g in sorted(I)}
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    for t in list(red_map.values()) + list(blue_map.values()) + list(s_map.values()) + list(f_map.values()) + list(i_map.values()):
        glyf[t].recalcBounds(glyf)

    # GDEF: twins keep their letter's class (so marks and ligatures behave).
    gdef = font["GDEF"].table
    if gdef.GlyphClassDef:
        cd = gdef.GlyphClassDef.classDefs
        for m in (red_map, blue_map, s_map, f_map, i_map):
            for src, dst in m.items():
                if src in cd:
                    cd[dst] = cd[src]

    # Feature code.
    def cls(names):
        return "[" + " ".join(sorted(names)) + "]"
    L = "@LAAL_L"
    ctx = set(letters) | set(red_map.values()) | set(s_map.values()) | set(f_map.values()) | set(i_map.values())
    fea = [f"{L} = {cls(letters)};", f"@LAAL_CTX = {cls(ctx)};"]
    to_e = dict(red_map)
    for m in (s_map, f_map, i_map):
        for g, t in m.items():
            to_e[t] = red_map[g]
    fea.append("lookup LAAL_E {\n" + "\n".join(f"  sub {g} by {t};" for g, t in to_e.items()) + "\n} LAAL_E;")
    fea.append("lookup LAAL_A {\n" + "\n".join(f"  sub {g} by {t};" for g, t in blue_map.items()) + "\n} LAAL_A;")
    fea.append("lookup LAAL_TO_S {\n" + "\n".join(f"  sub {g} by {t};" for g, t in s_map.items()) + "\n} LAAL_TO_S;")
    fea.append("lookup LAAL_TO_F {\n" + "\n".join([f"  sub {g} by {t};" for g, t in f_map.items()]
               + [f"  sub {s_map[g]} by {t};" for g, t in i_map.items()]) + "\n} LAAL_TO_F;")

    def marked_seq(seq):
        return " ".join(f"{g}' lookup LAAL_E" if g in red_map else f"{g}'" for g in seq)
    def plain(seq):
        return " ".join(f"{g}'" for g in seq)

    # Start and end of words: a letter with no letter before it (after it) gets the start (end) marker.
    starts = cls(s_map)
    ends = cls(list(f_map) + [s_map[g] for g in i_map])
    fea.append(f"lookup LAAL_MARK_S {{\n  ignore sub @LAAL_CTX {starts}';\n  sub {starts}' lookup LAAL_TO_S;\n}} LAAL_MARK_S;")
    fea.append(f"lookup LAAL_MARK_F {{\n  ignore sub {ends}' @LAAL_CTX;\n  sub {ends}' lookup LAAL_TO_F;\n}} LAAL_MARK_F;")
    # Placeholder, replaced after compiling by the real word rules (build_words_lookup).
    first = sorted(s_map.values())[0]
    fea.append(f"lookup LAAL_WORDS {{\n  sub {first}' lookup LAAL_E {first};\n}} LAAL_WORDS;")
    # The word rules mark a word's first letter (and the first letter after a space or half-space); the line
    # then runs on to the end of the word.
    inner = set(red_map) & letters | set(f_map.values())
    fea.append(f"lookup LAAL_PROP {{\n  sub {cls(set(red_map[g] for g in red_map if g in letters))} {cls(inner)}' lookup LAAL_E;\n}} LAAL_PROP;")

    unmark = {t: g for m in (s_map, f_map, i_map) for g, t in m.items()}
    fea.append("lookup LAAL_UNMARK {\n" + "\n".join(f"  sub {t} by {g};" for t, g in unmark.items()) + "\n} LAAL_UNMARK;")
    # Loose «می»/«نمی» and suffixes. Runs after the word rules, so its context counts a red letter as a letter.
    fea.append(f"@LAAL_LR = {cls(set(letters) | set(red_map[g] for g in red_map if g in letters))};")
    LR = "@LAAL_LR"
    loose = ["lookup LAAL_LOOSE {"]
    for seq in sorted(prefix_seqs, key=len, reverse=True):
        loose.append(f"  ignore sub {LR} {plain(seq)};")
        loose.append(f"  sub {marked_seq(seq)} space' lookup LAAL_E {LR};")
    for seq in sorted(suffix_seqs, key=len, reverse=True):
        # The suffix must stand alone: no letter after it (the rule starts at the space, so say so there).
        loose.append(f"  ignore sub {LR} space' {' '.join(seq)} {LR};")
        loose.append(f"  sub {LR} space' lookup LAAL_E {marked_seq(seq)};")
    loose.append("} LAAL_LOOSE;")
    fea.append("\n".join(loose))
    # Lookups run in the order they are defined (their index), not the order the feature lists them.
    fea.append(f"lookup LAAL_BLUE {{\n  sub {cls(blue_map)} by {cls(blue_map.values())};\n}} LAAL_BLUE;")
    fea.append("feature calt {\n  script arab;\n  lookup LAAL_MARK_S;\n  lookup LAAL_MARK_F;\n"
               "  lookup LAAL_WORDS;\n  lookup LAAL_PROP;\n  lookup LAAL_UNMARK;\n  lookup LAAL_LOOSE;\n  lookup LAAL_BLUE;\n} calt;")
    fea_text = "\n\n".join(fea)
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build/laal.fea").write_text(fea_text, encoding="utf-8")
    offset = len(font["GSUB"].table.LookupList.Lookup)
    names = merge_gsub(font, fea_text)
    words_index, e_index = offset + names["LAAL_WORDS"], offset + names["LAAL_E"]

    rules = []
    for gs in seqs:
        m = marked_form(gs)
        recs = [i for i, g in enumerate(m) if g.endswith((".s", ".i"))]
        rules.append((tuple(m), recs))
    font["GSUB"].table.LookupList.Lookup[words_index] = build_words_lookup(font, rules, e_index)
    print("word subtables:", font["GSUB"].table.LookupList.Lookup[words_index].SubTableCount)

    # Colour: COLR layers paint the bar red or blue under the letter.
    layers = {}
    for src, t in red_map.items():
        layers[t] = [(src, 0xFFFF), (glyf[t].components[-1].glyphName, 0)]
    for src, t in blue_map.items():
        layers[t] = [(src, 0xFFFF), (glyf[t].components[-1].glyphName, 1)]
    font["COLR"] = buildCOLR(layers, version=0)
    font["CPAL"] = buildCPAL([[RED, BLUE]])

    # Names.
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 3, 4, 6, 10, 16, 17, 21, 22):
            name.removeNames(nameID=rec.nameID)
    version = (ROOT / "VERSION").read_text().strip()
    ps = FAMILY.replace(" ", "")
    for nid, val in {1: FAMILY, 2: "Regular", 3: f"{ps}-Regular;{version}", 4: f"{FAMILY} Regular",
                     5: f"Version {version}", 6: f"{ps}-Regular",
                     0: "Copyright 2015 The Vazirmatn Project Authors (https://github.com/rastikerdar/vazirmatn), "
                        "Copyright 2026 The Laal Project Authors (https://github.com/Laal-Community/laal-font)",
                     8: "Laal Community", 9: "Laal Community; letters by Saber Rastikerdar (Vazirmatn)",
                     11: "https://github.com/Laal-Community/laal-font",
                     10: "Vazirmatn's letters with OpenType rules that draw a line under misspelt Persian and Dari "
                         "words. The text itself never changes.",
                     13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                         "This license is available with a FAQ at: https://openfontlicense.org",
                     14: "https://openfontlicense.org"}.items():
        name.setName(val, nid, 3, 1, 0x409)
    major, minor = version.split(".")[:2]
    font["head"].fontRevision = float(f"{major}.{minor}")

    # A visible .notdef (a box), so a missing letter shows as a box and not as a space.
    adv = hmtx.metrics[".notdef"][0] or 1200
    nd = Glyph()
    t, w, h0, h1 = 100, adv - 200, 0, 1400
    nd.coordinates = GlyphCoordinates([(100, h0), (100, h1), (100 + w, h1), (100 + w, h0),
                                       (100 + t, h0 + t), (100 + w - t, h0 + t), (100 + w - t, h1 - t), (100 + t, h1 - t)])
    nd.endPtsOfContours = [3, 7]
    nd.flags = bytearray([1] * 8)
    nd.numberOfContours = 2
    nd.program = Program(); nd.program.fromBytecode(b"")
    glyf.glyphs[".notdef"] = nd
    hmtx.metrics[".notdef"] = (adv, 100)

    # Design and supported scripts (meta table).
    meta = newTable("meta")
    meta.data = {"dlng": "Arab", "slng": "Arab, Latn"}
    font["meta"] = meta

    OUT.mkdir(exist_ok=True)
    stem = FAMILY.replace(" ", "")
    font.save(OUT / f"{stem}-Regular.ttf")
    font.flavor = "woff2"
    font.save(OUT / f"{stem}-Regular.woff2")
    for f in sorted(OUT.iterdir()):
        if f.name.startswith(stem + "-"):
            print(f.name, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    sys.exit(main())
