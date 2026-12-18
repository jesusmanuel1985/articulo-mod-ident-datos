#!/usr/bin/env python3
"""
analizar_articulo.py — Análisis estructural y de consistencia de un artículo o tesis en LaTeX.

Uso básico:
    python analizar_articulo.py paper.tex --bib references.bib
Opciones útiles:
    --idioma es                 texto en español (por defecto: en)
    --sinonimos sin.json        fusiona variantes de un mismo concepto en la red {"testing bench": "test bench", ...}
    --resumenes res.json        resúmenes de las referencias {"clave_bib": "texto del resumen", ...}
    --buscar-resumenes          descarga los resúmenes por DOI (Semantic Scholar, luego Crossref)
    --salida carpeta            carpeta de resultados (por defecto: analisis_<nombre del .tex>)

Instalación (una vez):
    pip install spacy pylatexenc scikit-learn networkx matplotlib numpy requests
    python -m spacy download en_core_web_sm      # o es_core_news_sm para --idioma es

Resultados: figuras PNG numeradas y un informe Markdown (informe.md) con los hallazgos.
Las métricas son indicadores para orientar la revisión, no veredictos: cada hallazgo debe verificarse leyendo el texto.
"""
import argparse, collections, difflib, itertools, json, math, os, re, sys, warnings
import numpy as np
warnings.filterwarnings("ignore")

# ============================================================================ léxicos por idioma
LEX = {
    "en": {
        "modelo": "en_core_web_sm",
        "genericos": set("""section figure table eq n study work paper aspect term value order number case way point
            result purpose choice consequence fact reason view respect part form use lack contrast addition example
            instance approach one other both each latter former aim step subject direction limitation question range
            level condition system response change time state parameter experiment comparison controller temperature
            scale basis kind type set means effect""".split()),
        "adj_vacios": set("""approximately significant main different same several such first second current additional
            larger large high low present key real actual new further various certain overall""".split()),
        # Hyland (2005), adaptado: marcadores de aserción (boosters) y atenuación (hedges), por lema
        "boosters": set("""demonstrate confirm establish prove clearly evident obviously undoubtedly certainly always
            never definitely conclusively substantially considerably""".split()),
        "hedges": set("""suggest indicate may might could appear seem likely unlikely possibly perhaps probably
            plausible tend potentially partially approximately presumably somewhat relatively""".split()),
        "significativo": r"\bsignificant(ly)?\b",
        "limitaciones": [
            (r"future (work|research|stud|campaign|investigation|experimental)|subject for future|direction for future|left for future|further (investigation|work|tests|research|stud)|planned to|is planned", "trabajo futuro"),
            (r"beyond the scope|out of (the )?scope", "fuera de alcance"),
            (r"(was|were|is|are|has|have) not (been )?(evaluated|assessed|determined|investigated|isolated|quantified|considered|addressed|tested|separated)|do(es)? not (quantify|separate|isolate)", "no evaluado"),
            (r"could not be (determined|established|resolved|explained|identified)|not explained by|remains? (an )?open", "no resuelto"),
            (r"limitations?.{0,60}(this|current|present|proposed|acknowledg|attributed|recogni)|(acknowledg|recogni|further|two|main).{0,25}limitations?", "limitación reconocida"),
        ],
        "autorref": r"\b(this (study|work|paper|article|implementation|platform)|the present|our|we|future work|motivates)\b",
        "stop_lim": set("""future work subject direction identify identified plan planned limitation limitations evaluate evaluated
            study scope present current experimental run campaign further acknowledge recognize assess assessed determine
            determined establish established available measurement measurements aspect require would could""".split()),
        "movidas": {  # modelo CARS (Swales), reglas simples
            3: r"\b(this (study|work|paper|article)|the present (study|work)|we (propose|present|develop)|the (objective|aim|goal) of|is organized as follows|contribution of this|to this end|specifically, the study|the remainder of)\b",
            2: r"\b(gap|lack of|lack|untested|remains? (largely )?(untested|confined|limited|absent|unexplored|an open)|confined to|few (documented|studies|attempts|works)|limited (experimental|number|attention|validation)|not (been )?(addressed|explored|tested|validated)|rarely|scarce|insufficient|does not fully|open (challenge|question)|largely absent)\b",
            1: r"\b(plays? a (critical|key|fundamental|important) role|has emerged|widely|increasing|growing|essential|important|according to)\b",
        },
        "conclusiones": r"conclu",
    },
    "es": {
        "modelo": "es_core_news_sm",
        "genericos": set("""sección figura tabla ecuación estudio trabajo aspecto término valor orden número caso forma
            punto resultado propósito elección consecuencia hecho razón parte uso falta ejemplo enfoque paso sujeto
            dirección limitación pregunta rango nivel condición sistema respuesta cambio tiempo estado parámetro
            experimento comparación controlador temperatura escala base tipo efecto capítulo""".split()),
        "adj_vacios": set("""aproximadamente significativo principal diferente mismo varios tal primero segundo actual
            adicional grande alto bajo presente clave real nuevo diverso cierto general""".split()),
        "boosters": set("""demostrar confirmar establecer probar claramente evidente obviamente indudablemente
            ciertamente siempre nunca definitivamente mostrar sustancialmente considerablemente""".split()),
        "hedges": set("""sugerir indicar poder parecer probable improbable posiblemente quizás probablemente plausible
            tender potencialmente parcialmente aproximadamente presumiblemente relativamente""".split()),
        "significativo": r"\bsignificativ(o|a|os|as|amente)\b",
        "limitaciones": [
            (r"trabajo(s)? futuro|investigaci[oó]n futura|estudios futuros|se (plantea|propone) (a futuro|como trabajo)|queda(n)? pendiente", "trabajo futuro"),
            (r"fuera del alcance|excede el alcance", "fuera de alcance"),
            (r"no (se )?(fue|fueron|ha sido|han sido)? ?(evaluad|analizad|cuantificad|considerad|abordad|probad)|no se (evalu|analiz|cuantific|consider|abord|prob)", "no evaluado"),
            (r"no (se )?pudo (determinar|establecer|resolver|explicar)|sigue abiert|pregunta abierta", "no resuelto"),
            (r"limitaci[oó]n(es)?.{0,60}(este|esta|actual|presente|propuest|reconoc|atribu)|(reconoc|principal|otra|dos).{0,25}limitaci[oó]n", "limitación reconocida"),
        ],
        "autorref": r"\b(este (estudio|trabajo)|esta (tesis|investigaci[oó]n)|el presente|nuestr|trabajo futuro)\b",
        "stop_lim": set("""trabajo futuro futura limitación limitaciones evaluar evaluado estudio alcance presente actual experimental
            campaña reconocer determinar establecer medición aspecto requerir""".split()),
        "movidas": {
            3: r"\b(este (estudio|trabajo|art[ií]culo)|la presente (tesis|investigaci[oó]n)|el (objetivo|prop[oó]sito) de|se organiza como sigue|la contribuci[oó]n|en este trabajo|proponemos|presentamos)\b",
            2: r"\b(sin embargo|no obstante|a pesar de|aunque|brecha|vac[ií]o|falta|escas|pocos|limitad|no se ha|desaf[ií]o|reto)\b",
            1: r"\b(juega un papel|rol (clave|fundamental|importante)|ha surgido|ampliamente|creciente|esencial|importante|seg[uú]n)\b",
        },
        "conclusiones": r"conclu",
    },
}
UK_US = [(r"isation", "ization"), (r"isations", "izations"), (r"ise$", "ize"), (r"ised$", "ized"), (r"ises$", "izes"),
         (r"ising$", "izing"), (r"iser$", "izer"), (r"our$", "or"), (r"ours$", "ors"), (r"elling$", "eling"),
         (r"elled$", "eled"), (r"yse$", "yze"), (r"ysed$", "yzed"), (r"tre$", "ter"), (r"tres$", "ters"),
         (r"efact$", "ifact"), (r"efacts$", "ifacts")]
SECCIONES_EXCLUIDAS = r"^S[0-9]+\. |supplementar|suplementari|nomencl|notation|symbol|acknowledg|agradec|abreviat|simbolog|funding|financiamiento|author contrib|declaration|data availab|credit"
NOMENCLATURA = r"nomencl|notation|symbol|simbolog|lista de s[ií]mbolos|abreviat"
ENV_MATEMATICA = ("equation", "align", "gather", "multline", "eqnarray", "displaymath", "flalign")
ENV_FLOTANTE = ("figure", "table", "algorithm", "longtable", "tabular", "wrapfigure", "wraptable", "sidewaystable")

# ============================================================================ utilidades LaTeX
def leer_tex(ruta, vistos=None):
    """Lee el archivo principal resolviendo \\input e \\include y elimina comentarios."""
    vistos = vistos or set()
    ruta = os.path.abspath(ruta)
    if ruta in vistos or not os.path.exists(ruta):
        return ""
    vistos.add(ruta)
    txt = open(ruta, encoding="utf-8", errors="replace").read()
    txt = "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in txt.split("\n"))
    base = os.path.dirname(ruta)
    def sustituir(m):
        nombre = m.group(2).strip()
        cand = os.path.join(base, nombre if nombre.endswith(".tex") else nombre + ".tex")
        return "\n" + leer_tex(cand, vistos) + "\n"
    return re.sub(r"\\(input|include)\{([^}]+)\}", sustituir, txt)

def balance(s, i):
    """Devuelve el contenido entre la llave en s[i]=='{' y su cierre, y el índice final."""
    prof, j = 0, i
    while j < len(s):
        if s[j] == "{" and (j == 0 or s[j - 1] != "\\"):
            prof += 1
        elif s[j] == "}" and s[j - 1] != "\\":
            prof -= 1
            if prof == 0:
                return s[i + 1:j], j
        j += 1
    return s[i + 1:], len(s)

def leer_bib(ruta):
    """Parser mínimo de .bib: clave -> {title, doi, year}."""
    refs = {}
    if not ruta or not os.path.exists(ruta):
        return refs
    txt = open(ruta, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"@\w+\s*\{\s*([^,\s]+)\s*,", txt):
        clave, ini = m.group(1), m.end()
        fin = txt.find("\n@", ini)
        cuerpo = txt[ini: fin if fin > 0 else len(txt)]
        campos = {}
        for c in ("title", "doi", "year", "abstract"):
            mm = re.search(rf"\b{c}\s*=\s*", cuerpo, re.I)
            if not mm:
                continue
            k = mm.end()
            if cuerpo[k] == "{":
                val, _ = balance(cuerpo, k)
            else:
                val = re.match(r'"([^"]*)"|([^,\n]+)', cuerpo[k:]).group(0).strip('"')
            campos[c] = re.sub(r"\s+", " ", re.sub(r"\\[a-zA-Z]+", "", val).replace("{", "").replace("}", "")).strip()
        if "doi" in campos:
            campos["doi"] = re.sub(r"^https?://(dx\.)?doi\.org/", "", campos["doi"])
        refs[clave] = campos
    return refs

class Limpiador:
    def __init__(self):
        from pylatexenc.latex2text import LatexNodes2Text
        self.l2t = LatexNodes2Text(math_mode="remove", strict_latex_spaces=True)

    def __call__(self, txt, conservar_refs=False):
        txt = re.sub(r"\\label\{.*?\}", "", txt)
        txt = re.sub(r"~?\\cite[pt]?\*?(\[[^\]]*\])?\{.*?\}", "", txt)
        txt = re.sub(r"\\(?:eq|auto|c|C)?ref\{.*?\}", "0", txt)
        txt = re.sub(r"\\(?:qty|SI)(?:\[[^\]]*\])?\{([^{}]*)\}\{\\percent\}", r"\1%", txt)
        txt = re.sub(r"\\qtyrange(\[[^\]]*\])?\{(.*?)\}\{(.*?)\}\{.*?\}", r"\2 to \3", txt)
        txt = re.sub(r"\\(?:qty|SI)(?:\[[^\]]*\])?\{(.*?)\}\{(.*?)\}", r"\1 UNIT{\2}", txt)
        txt = re.sub(r"\\num(\[[^\]]*\])?\{(.*?)\}", r"\2", txt)
        txt = re.sub(r"\\(unit|si)\{.*?\}", "", txt)
        txt = re.sub(r"UNIT\{.*?\}", "", txt)
        txt = re.sub(r"\\item(\[[^\]]*\])?", " ", txt)
        txt = re.sub(r"\\multicolumn\{[^{}]*\}\{[^{}]*(?:\{[^{}]*\})?[^{}]*\}", "", txt)
        txt = re.sub(r"\\makecell(\[[^\]]*\])?", "", txt)
        txt = re.sub(r"\\(begin|end)\{(itemize|enumerate|description|center|flushleft)\}", " ", txt)
        txt = re.sub(r"(?<!\\)\$\$.*?(?<!\\)\$\$", " ", txt, flags=re.S)
        txt = re.sub(r"(?<!\\)\$(.*?)(?<!\\)\$", lambda m: " " + " ".join(re.findall(r"=\s*([-−]?\d+(?:\.\d+)?)(?![\d^])", m.group(1))) + " ", txt, flags=re.S)
        txt = re.sub(r"\\\(.*?\\\)", " ", txt, flags=re.S)
        try:
            txt = self.l2t.latex_to_text(txt)
        except Exception:
            txt = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", txt).replace("{", "").replace("}", "")
        return re.sub(r"\s+", " ", txt).strip()

# ============================================================================ segmentación
def segmentar(tex, limpiar):
    """Devuelve documento estructurado: resumen, secciones, párrafos, flotantes, matemáticas y nomenclatura."""
    doc = {"resumen": "", "secciones": [], "parrafos": [], "tablas": [], "matematica": [], "nomenclatura": ""}
    cuerpo = tex
    m = re.search(r"\\begin\{document\}(.*?)(\\end\{document\}|$)", tex, re.S)
    if m:
        cuerpo = m.group(1)
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", cuerpo, re.S)
    if m:
        doc["resumen_tex"] = m.group(1)
        doc["resumen"] = limpiar(m.group(1))
        cuerpo = cuerpo.replace(m.group(0), "\n")
    cuerpo = re.sub(r"\\begin\{frontmatter\}.*?\\end\{frontmatter\}", "\n", cuerpo, flags=re.S)
    cuerpo = re.sub(r"\\begin\{keywords?\}.*?\\end\{keywords?\}", "\n", cuerpo, flags=re.S)
    cuerpo = re.sub(r"\\(bibliography|bibliographystyle|printbibliography|appendix)(\{[^}]*\})?", "\n", cuerpo)

    niveles = {"part": -1, "chapter": 0, "section": 1, "subsection": 2, "subsubsection": 3}
    patron_sec = re.compile(r"\\(part|chapter|section|subsection|subsubsection)(\*?)\s*(\[[^\]]*\])?\s*\{")
    presentes = sorted({niveles[x.group(1)] for x in patron_sec.finditer(cuerpo)})
    contadores = collections.defaultdict(int)

    sec = {"id": "Resumen", "titulo": "Resumen", "nivel": -9, "excluida": False, "etiquetas": [], "refs": [], "citas": []}
    if doc["resumen"]:
        doc["secciones"].append(sec)
        doc["parrafos"].append({"sec": "Resumen", "texto": doc["resumen"], "tex": doc.get("resumen_tex", ""), "pos": 0})
    sec = {"id": "Preliminar", "titulo": "Preliminar", "nivel": -9, "excluida": True, "etiquetas": [], "refs": [], "citas": []}

    def cosechar(bloque, s):
        s["etiquetas"] += re.findall(r"\\label\{(.+?)\}", bloque)
        s["refs"] += re.findall(r"\\(?:eq|auto|c|C)?ref\{(.+?)\}", bloque)
        for grp in re.findall(r"\\cite[pt]?\*?(?:\[[^\]]*\])?\{(.+?)\}", bloque):
            s["citas"] += [c.strip() for c in grp.split(",") if c.strip()]

    # recorrer secciones por posición
    marcas = []
    for x in patron_sec.finditer(cuerpo):
        titulo, fin = balance(cuerpo, x.end() - 1)
        marcas.append((x.start(), fin + 1, x.group(1), bool(x.group(2)), titulo))
    trozos = []
    ant = 0
    for ini, fin, tipo, estrella, titulo in marcas:
        trozos.append((None, cuerpo[ant:ini]))
        trozos.append(((tipo, estrella, titulo), cuerpo[ini:fin]))
        ant = fin
    trozos.append((None, cuerpo[ant:]))

    posicion = 0
    for meta, texto in trozos:
        if meta is not None:
            tipo, estrella, titulo = meta
            nivel = niveles[tipo]
            titulo_limpio = limpiar(re.sub(r"\\label\{.*?\}", "", titulo))
            if estrella:
                sid = titulo_limpio[:18]
                excl = bool(re.search(SECCIONES_EXCLUIDAS, titulo_limpio, re.I))
            else:
                contadores[nivel] += 1
                for k in list(contadores):
                    if k > nivel:
                        contadores[k] = 0
                usados = [n for n in presentes if n <= nivel and n >= min(p for p in presentes if p >= 0)]
                sid = ".".join(str(contadores[n]) for n in usados if contadores[n] > 0)
                excl = bool(re.search(SECCIONES_EXCLUIDAS, titulo_limpio, re.I))
            sec = {"id": sid, "titulo": titulo_limpio, "nivel": nivel, "excluida": excl,
                   "etiquetas": [], "refs": [], "citas": [], "estrella": estrella}
            doc["secciones"].append(sec)
            cosechar(texto, sec)
            if re.search(NOMENCLATURA, titulo_limpio, re.I):
                sec["es_nomenclatura"] = True
            continue
        if sec.get("es_nomenclatura"):
            doc["nomenclatura"] += texto
            continue
        cosechar(texto, sec)
        # matemáticas (para notación): en línea, display y entornos
        if not sec["excluida"]:
            for mm in re.finditer(r"(?<!\\)\$\$(.+?)(?<!\\)\$\$|(?<!\\)\$(.+?)(?<!\\)\$|\\\[(.+?)\\\]|\\\((.+?)\\\)", texto, re.S):
                doc["matematica"].append((sec["id"], next(g for g in mm.groups() if g is not None)))
            for env in ENV_MATEMATICA:
                for mm in re.finditer(rf"\\begin\{{{env}\*?\}}(.*?)\\end\{{{env}\*?\}}", texto, re.S):
                    doc["matematica"].append((sec["id"], mm.group(1)))
        # tablas (para cifras)
        for mm in re.finditer(r"\\begin\{(tabular\*?|longtable|tabularx)\}(.*?)\\end\{\1\}", texto, re.S):
            cap = re.search(r"\\caption\{", texto[max(0, mm.start() - 1500): mm.start()])
            doc["tablas"].append({"sec": sec["id"], "tex": mm.group(2)})
        # prosa: quitar flotantes y ecuaciones (estas quedan como marcador)
        prosa = texto
        for env in ENV_MATEMATICA:
            prosa = re.sub(rf"\\begin\{{{env}\*?\}}.*?\\end\{{{env}\*?\}}", " [EQ] ", prosa, flags=re.S)
        prosa = re.sub(r"\\\[.*?\\\]", " [EQ] ", prosa, flags=re.S)
        for env in ENV_FLOTANTE:
            prosa = re.sub(rf"\\begin\{{{env}\*?\}}.*?\\end\{{{env}\*?\}}", "\n\n", prosa, flags=re.S)
        if sec["excluida"]:
            continue
        for bloque in re.split(r"\n\s*\n", prosa):
            t = limpiar(bloque).replace("[EQ]", " ").strip()
            t = re.sub(r"\s+([,.;:])", r"\1", re.sub(r"\s+", " ", t))
            if len(t.split()) >= 20:
                posicion += len(t.split())
                doc["parrafos"].append({"sec": sec["id"], "texto": t, "tex": bloque, "pos": posicion})
    return doc

def palabras_vacias(idioma):
    if idioma == "en":
        from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
        return sorted(ENGLISH_STOP_WORDS)
    from spacy.lang.es.stop_words import STOP_WORDS
    return sorted(STOP_WORDS)

def principal(sid):
    return sid.split(".")[0]

def etiqueta_corta(s):
    palabras = [w for w in re.findall(r"[\wáéíóúñÁÉÍÓÚÑ\-]+", s["titulo"]) if len(w) > 3]
    corto = palabras[0][:13] if palabras else s["titulo"][:13]
    return f"{s['id']} {corto}" if s["id"] not in ("Resumen",) else "Resumen"

# ============================================================================ procesamiento lingüístico
class Procesador:
    def __init__(self, idioma, sinonimos):
        import spacy
        self.lex = LEX[idioma]
        try:
            self.nlp = spacy.load(self.lex["modelo"], disable=["ner"])
        except OSError:
            sys.exit(f"Falta el modelo de spaCy. Ejecuta: python -m spacy download {self.lex['modelo']}")
        self.sin = {k.lower(): v for k, v in (sinonimos or {}).items()}

    def normalizar(self, lema):
        if lema in self.sin:
            return self.sin[lema]
        pal = lema.split()
        for k in (2, 1):
            if len(pal) > k and " ".join(pal[-k:]) in self.sin:
                return self.sin[" ".join(pal[-k:])]
        return lema

    def conceptos(self, oracion):
        out = []
        for ch in oracion.noun_chunks:
            toks = [t for t in ch if t.pos_ in ("NOUN", "PROPN", "ADJ") and not t.is_stop and not t.like_num
                    and t.is_alpha and t.lemma_.lower() not in self.lex["adj_vacios"]]
            if not toks:
                continue
            lema = self.normalizar(" ".join(t.lemma_.lower() for t in toks[-3:]))
            if lema in self.lex["genericos"] or len(lema) < 3:
                continue
            out.append(lema)
        return out

def procesar(doc, P):
    for p in doc["parrafos"]:
        d = P.nlp(p["texto"])
        p["palabras"] = sum(t.is_alpha for t in d)
        p["lemas"] = " ".join(t.lemma_.lower() for t in d if t.is_alpha and not t.is_stop and len(t) > 2)
        p["oraciones"] = []
        for s in d.sents:
            p["oraciones"].append({"texto": s.text.strip(), "conceptos": sorted(set(P.conceptos(s))),
                                   "lemas": [t.lemma_.lower() for t in s if t.is_alpha],
                                   "chunks": [" ".join(t.lemma_.lower() for t in ch if t.is_alpha and not t.is_stop)
                                              for ch in s.noun_chunks]})
        p["conceptos"] = [c for o in p["oraciones"] for c in o["conceptos"]]

# ============================================================================ figuras: utilidades
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
PAL = ["#1b6ca8", "#e07b39", "#3a9d5d", "#b8435a", "#7b5ea7", "#8c6d31", "#4aa3a3", "#c2a83e"]

def guardar(fig, ruta):
    fig.savefig(ruta, dpi=150, bbox_inches="tight")
    plt.close(fig)

# ============================================================================ A. estructura (figuras 1 a 5)
def analisis_estructura(doc, out, R):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    import networkx as nx
    par = doc["parrafos"]
    corto = {s["id"]: etiqueta_corta(s) for s in doc["secciones"]}
    n = len(par)

    # --- similitud LSA
    X = TfidfVectorizer(min_df=2, sublinear_tf=True, ngram_range=(1, 2)).fit_transform([p["lemas"] for p in par])
    k = max(2, min(30, X.shape[1] - 1, n - 1))
    Z = normalize(TruncatedSVD(n_components=k, random_state=0).fit_transform(X))
    S = Z @ Z.T
    local = np.array([S[i, i + 1] for i in range(n - 1)])
    grandes = []
    for p in par:
        g = principal(p["sec"])
        if g not in grandes:
            grandes.append(g)
    idx = {g: [i for i, p in enumerate(par) if principal(p["sec"]) == g] for g in grandes}
    M = np.array([[S[np.ix_(idx[a], idx[b])].mean() for b in grandes] for a in grandes])
    cohesion = {g: (float(np.mean([S[a, b] for a in idx[g] for b in idx[g] if a < b])) if len(idx[g]) > 1 else None) for g in grandes}
    palabras = {g: sum(par[i]["palabras"] for i in idx[g]) for g in grandes}
    total = sum(palabras.values())
    R["estructura"] = {"cohesion": cohesion, "palabras": palabras, "total": total, "M": M, "grandes": grandes}
    nombre_g = {g: corto.get(g, g) for g in grandes}

    # --- red de co-ocurrencia
    df = collections.Counter(c for p in par for o in p["oraciones"] for c in o["conceptos"])
    top = [c for c, f in df.most_common(45) if f >= 4]
    co = collections.Counter()
    for p in par:
        for o in p["oraciones"]:
            for a, b in itertools.combinations(sorted(c for c in o["conceptos"] if c in top), 2):
                co[(a, b)] += 1
    G = nx.Graph()
    G.add_nodes_from(top)
    for (a, b), w in co.items():
        if w >= 2:
            G.add_edge(a, b, weight=w)
    G.remove_nodes_from([v for v in list(G) if G.degree(v) == 0])
    if G.number_of_edges() > 0:
        comms = sorted(nx.community.louvain_communities(G, weight="weight", seed=3), key=len, reverse=True)
        Q = nx.community.modularity(G, comms, weight="weight")
        btw = nx.betweenness_centrality(G, weight=lambda u, v, d: 1 / d["weight"])
    else:
        comms, Q, btw = [], 0.0, {}
    comm_de = {v: i for i, c in enumerate(comms) for v in c}
    perif = sorted([v for v in G if G.degree(v) == 1], key=lambda v: -df[v])
    R["red"] = {"comms": [sorted(c, key=lambda x: -df[x]) for c in comms], "Q": Q,
                "puentes": sorted(btw.items(), key=lambda x: -x[1])[:8], "perifericos": perif, "df": df}

    fig, ax = plt.subplots(figsize=(13, 9))
    if G.number_of_nodes():
        # 1. Separar la componente principal de las componentes menores desconectadas
        componentes = sorted(nx.connected_components(G), key=len, reverse=True)
        G_principal = G.subgraph(componentes[0]).copy()
        
        # Distribuir la componente conectada principal con un espaciado equilibrado
        pos = nx.spring_layout(G_principal, weight="weight", k=0.7, iterations=350, seed=42)

        # 2. Acomodar las componentes satélites (como iae-ise) de forma compacta en una esquina
        x_sat = -0.9
        y_sat = -0.85
        for comp in componentes[1:]:
            G_sub = G.subgraph(comp)
            sub_pos = nx.spring_layout(G_sub, k=1.15, seed=42)
            # Centrar el subgrafo cerca de (x_sat, y_sat)
            for nodo, p in sub_pos.items():
                pos[nodo] = np.array([x_sat + p[0] * 0.2, y_sat + p[1] * 0.2])
            x_sat += 0.35

        # 3. Dibujar aristas
        ws = np.array([G[u][v]["weight"] for u, v in G.edges()])
        nx.draw_networkx_edges(
            G, pos,
            width=0.6 + (ws / ws.max()) * 3.5,
            alpha=0.3,
            edge_color="#444444",
            ax=ax
        )

        # 4. Dibujar nodos
        node_sizes = [160 + df[v] * 20 for v in G]
        node_colors = [PAL[comm_de[v] % len(PAL)] for v in G]
        border_widths = [2.5 if btw.get(v, 0) > 0.08 else 0.8 for v in G]

        nx.draw_networkx_nodes(
            G, pos,
            node_size=node_sizes,
            node_color=node_colors,
            alpha=0.88,
            edgecolors="#111111",
            linewidths=border_widths,
            ax=ax
        )

        # 5. Etiquetas legibles ligeramente encima del nodo con fondo sutil
        for v, (x, y) in pos.items():
            es_puente = btw.get(v, 0) > 0.08
            offset_y = 0.035 + (0.001 * df[v])
            ax.text(
                x, y + offset_y, v,
                ha="center", va="bottom",
                fontsize=8 if not es_puente else 10,
                weight="bold" if es_puente else "normal",
                color="#000000",
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="#cccccc", alpha=0.75, linewidth=0.5)
            )

        # 6. Leyenda
        for i, c in enumerate(comms):
            ax.scatter([], [], c=PAL[i % len(PAL)], s=110, label=f"C{i+1}: " + ", ".join(sorted(c, key=lambda x: -df[x])[:3]))
        ax.legend(
            loc="upper left",
            frameon=True,
            facecolor="#ffffff",
            edgecolor="#d0d0d0",
            title="Comunidades (Louvain) · Top conceptos",
            fontsize=8.5,
            title_fontsize=9.5
        )

    # Ajustar márgenes para que no quede espacio vacío sobrante
    todos_x = [p[0] for p in pos.values()]
    todos_y = [p[1] for p in pos.values()]
    ax.set_xlim(min(todos_x) - 0.15, max(todos_x) + 0.15)
    ax.set_ylim(min(todos_y) - 0.15, max(todos_y) + 0.15)

    ax.set_title(
        f"1 · Red de co-ocurrencia de conceptos por oración · modularidad Q = {Q:.2f}\n"
        "tamaño = frecuencia · grosor = co-ocurrencias · borde grueso = concepto puente",
        fontsize=12, pad=12
    )
    ax.axis("off")
    plt.tight_layout()
    guardar(fig, f"{out}/fig01_red_conceptos.png")

    # --- matriz de párrafos + coherencia local
    limites = [i for i in range(1, n) if principal(par[i]["sec"]) != principal(par[i - 1]["sec"])]
    fig = plt.figure(figsize=(11, 13))
    ax = fig.add_axes([0.12, 0.33, 0.78, 0.62])
    im = ax.imshow(np.clip(S, 0, 1), cmap="magma_r", vmin=0, vmax=0.8)
    for b in limites:
        ax.axhline(b - .5, color="#1b6ca8", lw=.8); ax.axvline(b - .5, color="#1b6ca8", lw=.8)
    bordes = [0] + limites + [n]
    medios = [(a + b - 1) / 2 for a, b in zip(bordes[:-1], bordes[1:])]
    nombres = [nombre_g[principal(par[a]["sec"])] for a in bordes[:-1]]
    ax.set_xticks(medios); ax.set_xticklabels(nombres, rotation=45, ha="right")
    ax.set_yticks(medios); ax.set_yticklabels(nombres)
    ax.set_title("2 · Similitud semántica entre párrafos (LSA, coseno)\nbloques en la diagonal = secciones cohesionadas · manchas fuera = ideas retomadas")
    fig.colorbar(im, ax=ax, fraction=0.04).set_label("similitud")
    ax2 = fig.add_axes([0.12, 0.05, 0.7, 0.2])
    ax2.plot(range(1, n), local, "-o", ms=3, color="#333")
    ax2.axhline(local.mean(), ls="--", color="gray", lw=.8)
    for b in limites:
        ax2.axvline(b, color="#1b6ca8", lw=.8, alpha=.6)
    debiles = [i for i in np.argsort(local) if (i + 1) not in limites][:5]
    for i in debiles:
        ax2.plot(i + 1, local[i], "o", color="#b8435a", ms=7)
        ax2.annotate(f"p{i}→{i+1}", (i + 1, local[i]), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8, color="#b8435a")
    ax2.set_xlim(0, n); ax2.set_xlabel("índice de párrafo (líneas azules = cambio de sección)"); ax2.set_ylabel("sim(p, p+1)")
    ax2.set_title("Coherencia local entre párrafos consecutivos (rojo = caídas dentro de una misma sección)")
    guardar(fig, f"{out}/fig02_similitud_parrafos.png")
    R["coherencia"] = {"media": float(local.mean()),
                       "debiles": [(int(i), par[i]["sec"], float(local[i]), par[i + 1]["texto"][:110]) for i in debiles]}

    # --- matriz sección x sección (subsecciones)
    sids = [s["id"] for s in doc["secciones"] if any(p["sec"] == s["id"] for p in par)]
    C = np.array([normalize(Z[[i for i, p in enumerate(par) if p["sec"] == sid]].mean(0, keepdims=True))[0] for sid in sids])
    SS = np.clip(C @ C.T, 0, 1)
    fig, ax = plt.subplots(figsize=(max(7, .5 * len(sids) + 3), max(6, .45 * len(sids) + 2.5)))
    im = ax.imshow(SS, cmap="viridis", vmin=0, vmax=1)
    if len(sids) <= 26:
        for i in range(len(sids)):
            for j in range(len(sids)):
                ax.text(j, i, f"{SS[i,j]:.2f}".lstrip("0"), ha="center", va="center", fontsize=6.5, color="white" if SS[i, j] < .6 else "black")
    lab = [corto[s] for s in sids]
    ax.set_xticks(range(len(sids))); ax.set_xticklabels(lab, rotation=60, ha="right")
    ax.set_yticks(range(len(sids))); ax.set_yticklabels(lab)
    ax.set_title("3 · Similitud entre secciones (centroides LSA)")
    fig.colorbar(im, fraction=0.04)
    guardar(fig, f"{out}/fig03_similitud_secciones.png")

    # --- hilo de conceptos
    conc = [c for c in top if c in G][:34]
    if conc:
        primero = {c: min(i for i, p in enumerate(par) if c in p["conceptos"]) for c in conc}
        conc = sorted(conc, key=lambda c: primero[c])
        H = np.array([[sum(p["conceptos"].count(c) for p in par if p["sec"] == sid) /
                       max(1, sum(p["palabras"] for p in par if p["sec"] == sid)) * 1000 for sid in sids] for c in conc])
        fig, ax = plt.subplots(figsize=(max(9, .55 * len(sids) + 3), .32 * len(conc) + 2))
        ax.imshow(H, cmap="Blues", aspect="auto", vmax=max(1e-9, np.percentile(H, 97)))
        ax.set_xticks(range(len(sids))); ax.set_xticklabels(lab, rotation=60, ha="right")
        ax.set_yticks(range(len(conc))); ax.set_yticklabels(conc)
        for i, c in enumerate(conc):
            ax.get_yticklabels()[i].set_color(PAL[comm_de.get(c, 0) % 8])
        ax.set_title("4 · Hilo de conceptos (menciones por 1000 palabras) · orden de primera aparición\ncolor de etiqueta = comunidad de la figura 1")
        guardar(fig, f"{out}/fig04_hilo_conceptos.png")
        conc_res = [c for c in conc if any(c in p["conceptos"] for p in par if p["sec"] == "Resumen")]
        concl = [s["id"] for s in doc["secciones"] if re.search(P_LEX["conclusiones"], s["titulo"], re.I)]
        R["hilo"] = {
            "resumen_sin_conclusion": [c for c in conc_res if not any(c in p["conceptos"] for p in par if p["sec"] in concl)],
            "conclusion_sin_resumen": [c for c in conc[:15] if any(c in p["conceptos"] for p in par if p["sec"] in concl) and c not in conc_res],
            "interrumpidos": [c for c in conc if (lambda v: len(v) >= 3 and any(b - a >= 4 for a, b in zip(v[:-1], v[1:])))(
                [grandes.index(principal(p["sec"])) for p in par if c in p["conceptos"]])]}

    # --- referencias cruzadas y citas
    lab2sec = {l: s["id"] for s in doc["secciones"] for l in s["etiquetas"]}
    orden = {s["id"]: i for i, s in enumerate(doc["secciones"])}
    usadas = collections.Counter(r for s in doc["secciones"] for r in s["refs"])
    xref = collections.Counter()
    for s in doc["secciones"]:
        for r in s["refs"]:
            if r in lab2sec and principal(lab2sec[r]) != principal(s["id"]):
                xref[(principal(s["id"]), principal(lab2sec[r]))] += 1
    citas = {g: sum(len(s["citas"]) for s in doc["secciones"] if principal(s["id"]) == g) for g in grandes}
    R["refs"] = {
        "sin_referenciar": [l for l in lab2sec if usadas[l] == 0 and not re.match(r"(sec|subsec|ch|chap)", l)],
        "inexistentes": [r for r in usadas if r not in lab2sec],
        "adelante": [(s["id"], r, lab2sec[r]) for s in doc["secciones"] for r in s["refs"]
                     if r in lab2sec and orden[lab2sec[r]] > orden[s["id"]] and not re.match(r"(sec|subsec|ch)", r)
                     and principal(s["id"]) != "1"],
        "citas": citas}
    fig, (ax, axb) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [3, 1]})
    xs = {g: i for i, g in enumerate(grandes)}
    for (a, b), w in xref.items():
        if a in xs and b in xs:
            atras = xs[b] < xs[a]
            ax.add_patch(FancyArrowPatch((xs[a], 0), (xs[b], 0), connectionstyle="arc3,rad=-0.5", arrowstyle="-|>",
                                         mutation_scale=12, lw=.8 + w * .7, color="#1b6ca8" if atras else "#e07b39", alpha=.75))
    for g in grandes:
        ax.scatter(xs[g], 0, s=500, color="white", edgecolor="black", zorder=3)
        ax.text(xs[g], 0, g[:3], ha="center", va="center", zorder=4, weight="bold", fontsize=8)
        ax.text(xs[g], -.25 if xs[g] % 2 else .25, nombre_g[g], ha="center", fontsize=8)
    ax.set_xlim(-.6, len(grandes) - .4); ax.set_ylim(-2.2, 2.2); ax.axis("off")
    ax.plot([], [], color="#1b6ca8", lw=2, label="hacia atrás (retoma algo presentado)")
    ax.plot([], [], color="#e07b39", lw=2, label="hacia adelante (anuncia algo posterior)")
    ax.legend(loc="lower center", frameon=False)
    ax.set_title("5 · Referencias cruzadas entre secciones principales · grosor = nº de referencias")
    axb.barh([nombre_g[g] for g in grandes][::-1], [citas[g] for g in grandes][::-1], color="#7b5ea7")
    for i, g in enumerate(grandes[::-1]):
        axb.text(citas[g] + .3, i, str(citas[g]), va="center")
    axb.set_title("Citas bibliográficas por sección"); axb.spines[["top", "right"]].set_visible(False)
    guardar(fig, f"{out}/fig05_referencias.png")
    R["_Z"] = Z

# ============================================================================ B. notación y terminología (figura 6)
GRIEGAS = "alpha|beta|gamma|delta|epsilon|varepsilon|zeta|eta|theta|vartheta|kappa|lambda|mu|nu|xi|pi|rho|sigma|tau|phi|varphi|chi|psi|omega|Gamma|Theta|Lambda|Xi|Pi|Sigma|Phi|Psi|Omega"
DECOR = "dot|ddot|bar|hat|tilde|vec|mathbf|boldsymbol|mathcal|overline|bm"
PAT_SIM = re.compile(
    r"(\\Delta\s*)?"
    rf"((?:\\(?:{DECOR})\s*\{{\s*\\?[A-Za-z]+\s*\}})|\\(?:{GRIEGAS})(?![A-Za-z])|(?<![\\A-Za-z])[A-Za-z](?![A-Za-z]))"
    r"(\s*_\s*(?:\{(?:[^{}]|\{[^{}]*\})*\}|\\?[A-Za-z0-9]))?")

def simbolos(mat):
    mat = re.sub(r"\\(?:mathrm|text|textit|mathit|operatorname|textrm)\s*\{([^{}]*)\}", r"\1", mat)
    mat = re.sub(r"\\(left|right|big|Big|bigg|mid)\b", " ", mat)
    mat = re.sub(r"\\(begin|end|label|ref|eqref|tag|cite)\{[^}]*\}|\\mathbb\{[^}]*\}", " ", mat)
    out = []
    for m in PAT_SIM.finditer(mat):
        delta, base, sub = m.group(1), m.group(2), m.group(3)
        base = re.sub(r"\s+", "", base)
        decorado = base.startswith("\\") and not re.match(rf"\\(?:{GRIEGAS})$", base)
        griego = bool(re.match(rf"\\(?:{GRIEGAS})$", base))
        if not (sub or decorado or griego or delta):
            continue
        s = ""
        if sub:
            s = re.sub(r"^\s*_\s*", "", sub).strip()
            s = s[1:-1] if s.startswith("{") else s
            s = re.sub(r"\s+|\\,|\\;", "", s).replace("{", "").replace("}", "")
        out.append(((r"\Delta" if delta else "") + base, s))
    return out

def canon_sub(s):
    s = re.sub(r"i[-+]1", "i", s)
    s = re.sub(r"(?<=[A-Za-z])\d+$", "i", s)
    s = re.sub(r"^\d+(,\d+)*$", "i", s)
    return s

def nombre_sim(base, sub):
    return base + (f"_{{{sub}}}" if sub else "")

def analisis_notacion(doc, out, R, idioma):
    usados = collections.defaultdict(collections.Counter)   # (base, sub) -> secciones
    for sid, mat in doc["matematica"]:
        for b, s in simbolos(mat):
            usados[(b, s)][principal(sid)] += 1
    declarados = set()
    nom = doc["nomenclatura"]
    nom_math = re.findall(r"\\nomenclature(?:\[[^\]]*\])?\{(.+?)\}\{", nom)
    for fila in re.split(r"\\\\", nom):
        celda = fila.split("&")[0]
        nom_math += re.findall(r"(?<!\\)\$(.+?)(?<!\\)\$", celda)
    for mt in nom_math:
        for b, s in simbolos(mt):
            declarados.add((b, canon_sub(s)))
    hay_nom = bool(declarados)

    hallazgos = []   # (tipo, detalle, variantes[(base,sub)])
    por_base = collections.defaultdict(set)
    for (b, s) in usados:
        por_base[b].add(s)
    # a) mismo subíndice con distinta capitalización
    for b, subs in por_base.items():
        grupos = collections.defaultdict(set)
        for s in subs:
            grupos[s.lower()].add(s)
        for g in grupos.values():
            if len(g) > 1:
                hallazgos.append(("Subíndice con distinta capitalización", " vs ".join(nombre_sim(b, s) for s in sorted(g)), [(b, s) for s in g]))
    # b) subíndice abreviado vs completo
    for b, subs in por_base.items():
        lim = {s: re.sub(r",i$", "", s) for s in subs}
        for s1, s2 in itertools.combinations(sorted(subs), 2):
            a1, a2 = lim[s1], lim[s2]
            corto_, largo = sorted([a1, a2], key=len)
            if len(corto_) >= 3 and corto_ != largo and largo.lower().startswith(corto_.lower()) and s1.lower() != s2.lower():
                hallazgos.append(("Subíndice abreviado y completo", f"{nombre_sim(b, s1)} vs {nombre_sim(b, s2)}", [(b, s1), (b, s2)]))
    # c) misma letra base en mayúscula y minúscula con igual subíndice
    idx = collections.defaultdict(set)
    for (b, s) in usados:
        if re.fullmatch(r"[A-Za-z]", b) and s:
            idx[(b.lower(), s)].add(b)
    for (bl, s), bases in idx.items():
        if len(bases) > 1:
            hallazgos.append(("Letra base en mayúscula y minúscula", " vs ".join(nombre_sim(x, s) for x in sorted(bases)), [(x, s) for x in bases]))
    # d) usados y no declarados / declarados y no usados
    no_decl, no_usados = [], []
    if hay_nom:
        canon_usados = collections.defaultdict(collections.Counter)
        for (b, s), c in usados.items():
            canon_usados[(b, canon_sub(s))].update(c)
        for (b, s), c in sorted(canon_usados.items(), key=lambda x: -sum(x[1].values())):
            if (b, s) in declarados:
                continue
            if b.startswith(r"\dot") and {(re.sub(r"\\dot\{(\w+)\}", r"\1", b), x) for x in (s, "i")} & declarados:
                continue   # derivada temporal de un estado declarado
            if s in ("", "i") and (b, "i") in declarados:
                continue
            no_decl.append((nombre_sim(b, s), sum(c.values()), sorted(c)))
        no_usados = [nombre_sim(b, s) for (b, s) in sorted(declarados) if (b, s) not in {(x, canon_sub(y)) for (x, y) in usados}]

    # e) terminología: ortografía mixta (solo inglés) y variantes con guion/espacio
    texto = " ".join(p["texto"] for p in doc["parrafos"])
    palabras = collections.Counter(w.lower() for w in re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑ\-]+", texto))
    term = []
    if idioma == "en":
        vistos = set()
        lemas = collections.Counter(l for p in doc["parrafos"] for o in p["oraciones"] for l in o["lemas"])
        for fuente in (palabras, lemas):
          for w in [x for x in fuente if len(x) >= 6]:
            for pat, rp in UK_US:
                pp = pat + ("" if pat.endswith("$") else "$")
                if re.search(pp, w):
                    us = re.sub(pp, rp, w)
                    if us in fuente and us != w and (w, us) not in vistos:
                        vistos.add((w, us))
                        term.append(("Ortografía británica y estadounidense", f"{w} ({fuente[w]}) / {us} ({fuente[us]})", [w, us]))
    bigramas = collections.Counter()
    toks = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑ]+(?:-[A-Za-zÁÉÍÓÚáéíóúñÑ]+)*", texto.lower())
    for a, b in zip(toks[:-1], toks[1:]):
        bigramas[f"{a} {b}"] += 1
    formas = collections.defaultdict(collections.Counter)
    for w, c in palabras.items():
        if "-" in w or len(w) > 5:
            formas[w.replace("-", "")][w] += c
    for bg, c in bigramas.items():
        if all(len(x) >= 3 for x in bg.split()) and bg.replace(" ", "") in formas:
            formas[bg.replace(" ", "")][bg] += c
    for comp, var in formas.items():
        if len(var) > 1 and len(comp) > 6:
            term.append(("Compuesto escrito de varias formas", " / ".join(f"{k} ({v})" for k, v in var.most_common()), list(var)))

    # f) siglas
    defs = collections.defaultdict(list)
    for i, p in enumerate(doc["parrafos"]):
        if p["sec"] == "Resumen":
            continue
        for m in re.finditer(r"\(([A-Z][A-Za-z0-9\-]*[A-Z][A-Za-z0-9\-]*)s?\)", p["texto"]):
            if 2 <= len(m.group(1)) <= 8:
                defs[m.group(1)].append(((i, m.start()), p["sec"]))
    usos = collections.defaultdict(list)
    for i, p in enumerate(doc["parrafos"]):
        if p["sec"] == "Resumen":
            continue
        for m in re.finditer(r"(?<![%\w(])([A-Z][A-Z0-9\-]*[A-Z0-9])s?(?![\w)])", p["texto"]):
            sig = m.group(1)
            if sum(ch.isupper() for ch in sig) >= 2 and not re.fullmatch(r"[IVX]+", sig):
                usos[sig].append(((i, m.start()), p["sec"]))
    siglas = []
    for sig in sorted(set(defs) | set(usos)):
        u, d = usos.get(sig, []), defs.get(sig, [])
        if not d and len(u) >= 1:
            siglas.append((sig, "usada sin definir", len(u), principal(u[0][1])))
        elif d:
            if len(d) > 1:
                siglas.append((sig, f"definida {len(d)} veces", len(u), ", ".join(sorted({principal(x[1]) for x in d}))))
            antes = [x for x in u if x[0] < d[0][0]]
            if antes:
                siglas.append((sig, "usada antes de definirse", len(antes), principal(antes[0][1])))
            despues = [x for x in u if x[0] > d[0][0]]
            if len(despues) <= 1:
                siglas.append((sig, "definida y casi no usada después", len(despues), principal(d[0][1])))
    R["notacion"] = {"hallazgos": hallazgos, "no_declarados": no_decl, "no_usados": no_usados, "hay_nom": hay_nom,
                     "terminos": term, "siglas": siglas, "n_simbolos": len(usados)}

    # figura: matriz ítem x sección
    grandes = R["estructura"]["grandes"]
    filas, datos = [], []
    for tipo, det, var in hallazgos:
        for v in var:
            filas.append((tipo, nombre_sim(*v)))
            datos.append([usados[v].get(g, 0) for g in grandes])
    for tipo, det, var in term:
        for v in var:
            filas.append((tipo, v))
            patron = (rf"(?<![\w-]){re.escape(v[:-1])}\w*" if tipo.startswith("Ortograf") and v.endswith("e")
                      else rf"(?<![\w-]){re.escape(v)}(?![\w-])")
            datos.append([sum(1 for p in doc["parrafos"] if principal(p["sec"]) == g for _ in re.finditer(patron, p["texto"].lower())) for g in grandes])
    if filas:
        filas, datos = filas[:40], np.array(datos[:40], dtype=float)
        fig, ax = plt.subplots(figsize=(max(8, .6 * len(grandes) + 5), .32 * len(filas) + 2))
        ax.imshow(np.where(datos > 0, datos, np.nan), cmap="Oranges", aspect="auto")
        for i in range(len(filas)):
            for j in range(len(grandes)):
                if datos[i, j]:
                    ax.text(j, i, int(datos[i, j]), ha="center", va="center", fontsize=8)
        ax.set_yticks(range(len(filas))); ax.set_yticklabels([f[1] for f in filas], fontsize=8)
        tipos = [f[0] for f in filas]
        for i in range(1, len(filas)):
            if tipos[i] != tipos[i - 1] or (i % 2 == 0 and filas[i][0] == filas[i - 1][0] and False):
                ax.axhline(i - .5, color="black", lw=.6)
        for i in range(0, len(filas), 1):
            if i == 0 or tipos[i] != tipos[i - 1]:
                ax.text(len(grandes) - .4, i - .35, tipos[i], fontsize=8, style="italic", color="#b8435a", va="top")
        ax.set_xticks(range(len(grandes))); ax.set_xticklabels([g for g in grandes])
        ax.set_xlim(-.5, len(grandes) + 3.5)
        ax.set_title("6 · Variantes de notación y terminología: dónde aparece cada forma (nº de apariciones por sección)")
        guardar(fig, f"{out}/fig06_notacion.png")

# ============================================================================ C. limitaciones y trabajo futuro (figura 7)
def oraciones_doc(doc):
    for i, p in enumerate(doc["parrafos"]):
        acum = 0
        for o in p["oraciones"]:
            yield i, p, o, acum
            acum += len(o["texto"].split())

def es_conclusion(sid, doc):
    s = next((x for x in doc["secciones"] if x["id"] == principal(sid)), None)
    return bool(s and re.search(r"conclu", s["titulo"], re.I))

def analisis_limitaciones(doc, out, R, lex):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import AgglomerativeClustering
    items = []
    todas = []
    for i, p, o, acum in oraciones_doc(doc):
        todas.append((p["sec"], " ".join(o["lemas"])))
        if p["sec"] == "Resumen":
            continue
        intro = principal(p["sec"]) == principal(next((x["id"] for x in doc["secciones"] if x["id"] not in ("Resumen",) and not x["excluida"]), ""))
        if intro and not re.search(lex["autorref"], o["texto"], re.I):
            continue
        for pat, cat in lex["limitaciones"]:
            if re.search(pat, o["texto"], re.I):
                items.append({"sec": p["sec"], "cat": cat, "texto": o["texto"], "lemas": " ".join(o["lemas"]),
                              "x": p["pos"] - p["palabras"] + acum})
                break
    R["limitaciones"] = {"items": items, "grupos": []}
    if not items:
        return
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    base_stop = palabras_vacias("en" if lex is LEX["en"] else "es")
    vec = TfidfVectorizer(stop_words=base_stop + sorted(lex["stop_lim"]), min_df=1, sublinear_tf=True).fit([t for _, t in todas])
    Xi = vec.transform([it["lemas"] for it in items])
    if len(items) > 2:
        svd = TruncatedSVD(n_components=min(40, len(todas) - 1), random_state=0).fit(vec.transform([t for _, t in todas]))
        Zi = svd.transform(Xi)
        validos = np.linalg.norm(Zi, axis=1) > 1e-9
        etiquetas = np.arange(len(items)) + 10000
        if validos.sum() > 2:
            cl = AgglomerativeClustering(n_clusters=None, distance_threshold=0.75, metric="cosine",
                                         linkage="average").fit(normalize(Zi[validos]))
            etiquetas[validos] = cl.labels_
    else:
        etiquetas = list(range(len(items)))
    voc = np.array(vec.get_feature_names_out())
    conc_txt = [t for s, t in todas if es_conclusion(s, doc)]
    Xc = vec.transform(conc_txt) if conc_txt else None
    for k, it in enumerate(items):
        it["grupo"] = int(etiquetas[k])
        sim = (Xi[k] @ Xc.T).toarray().max() if Xc is not None else 0
        it["en_conclusiones"] = bool(sim >= 0.2) or es_conclusion(it["sec"], doc)
    grupos = []
    for g in sorted(set(etiquetas)):
        miembros = [it for it in items if it["grupo"] == g]
        cent = np.asarray(Xi[[k for k, it in enumerate(items) if it["grupo"] == g]].mean(0)).ravel()
        nombre = ", ".join(voc[np.argsort(cent)[::-1][:3]]) if cent.max() > 0 else "«" + " ".join(miembros[0]["texto"].split()[:5]) + "…»"
        grupos.append({"id": int(g), "nombre": nombre, "n": len(miembros), "secciones": sorted({principal(m["sec"]) for m in miembros}),
                       "recogido": any(m["en_conclusiones"] for m in miembros)})
    grupos.sort(key=lambda x: min(it["x"] for it in items if it["grupo"] == x["id"]))
    R["limitaciones"]["grupos"] = grupos

    orden = {g["id"]: i for i, g in enumerate(grupos)}
    fig, ax = plt.subplots(figsize=(13, .42 * len(grupos) + 2.5))
    total = R["estructura"]["total"]
    ini = {}
    for p in doc["parrafos"]:
        g = principal(p["sec"])
        ini.setdefault(g, p["pos"] - p["palabras"])
    gl = list(ini)
    for k, g in enumerate(gl):
        x0, x1 = ini[g], (ini[gl[k + 1]] if k + 1 < len(gl) else total)
        ax.axvspan(x0, x1, color="#f0f0f0" if k % 2 else "white", zorder=0)
        ax.text((x0 + x1) / 2, len(grupos) - .3, g[:10], ha="center", fontsize=8, color="#555")
    marcas = {"trabajo futuro": "o", "fuera de alcance": "s", "no evaluado": "D", "no resuelto": "^", "limitación reconocida": "*"}
    for it in items:
        y = orden[it["grupo"]]
        ax.scatter(it["x"], y, marker=marcas[it["cat"]], s=90, zorder=3,
                   facecolor="#3a9d5d" if it["en_conclusiones"] else "white", edgecolor="#3a9d5d" if it["en_conclusiones"] else "#b8435a", lw=1.5)
    ax.set_yticks(range(len(grupos)))
    ax.set_yticklabels([f"{g['nombre']}  ({g['n']})" for g in grupos], fontsize=8)
    for t, g in zip(ax.get_yticklabels(), grupos):
        t.set_color("#3a9d5d" if g["recogido"] else "#b8435a")
    ax.set_ylim(-.7, len(grupos) - .1); ax.invert_yaxis(); ax.set_xlim(0, total)
    ax.set_xlabel("posición en el artículo (palabras) · franjas = secciones principales")
    for cat, mk in marcas.items():
        ax.scatter([], [], marker=mk, color="gray", label=cat)
    ax.scatter([], [], marker="o", facecolor="#3a9d5d", edgecolor="#3a9d5d", label="recogida en conclusiones")
    ax.scatter([], [], marker="o", facecolor="white", edgecolor="#b8435a", label="no recogida")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=4, frameon=False, fontsize=8)
    ax.set_title("7 · Limitaciones y trabajo futuro: dónde se declaran y si llegan a las conclusiones\n(filas = temas agrupados automáticamente; etiqueta en rojo = tema ausente en conclusiones)")
    guardar(fig, f"{out}/fig07_limitaciones.png")

# ============================================================================ D. calibración de afirmaciones (figura 8)
def analisis_calibracion(doc, out, R, lex):
    grandes = R["estructura"]["grandes"]
    cont = {g: collections.Counter() for g in grandes}
    ejemplos_b = collections.defaultdict(list)
    signif = []
    for i, p, o, acum in oraciones_doc(doc):
        g = principal(p["sec"])
        lem = set(o["lemas"])
        b, h = lem & lex["boosters"], lem & lex["hedges"]
        cont[g]["b"] += len(b); cont[g]["h"] += len(h)
        if b and not any(re.search(pt, o["texto"], re.I) for pt, _ in lex["limitaciones"]):
            ejemplos_b[g].append((sorted(b), o["texto"]))
        if re.search(lex["significativo"], o["texto"], re.I):
            signif.append((g, o["texto"]))
    pal = R["estructura"]["palabras"]
    dens_b = np.array([cont[g]["b"] / max(1, pal[g]) * 1000 for g in grandes])
    dens_h = np.array([cont[g]["h"] / max(1, pal[g]) * 1000 for g in grandes])
    lim_por_sec = collections.Counter(principal(it["sec"]) for it in R["limitaciones"]["items"])
    tension = [(g, ejemplos_b[g][:3], lim_por_sec[g]) for g in grandes if ejemplos_b[g] and lim_por_sec[g] and
               (g == "Resumen" or es_conclusion(g, doc) or re.search(r"result|discus|resultado", next((s["titulo"] for s in doc["secciones"] if s["id"] == g), ""), re.I))]
    R["calibracion"] = {"dens_b": dict(zip(grandes, dens_b)), "dens_h": dict(zip(grandes, dens_h)),
                        "ejemplos": {g: ejemplos_b[g] for g in grandes}, "significativo": signif, "tension": tension}
    fig, ax = plt.subplots(figsize=(max(8, .9 * len(grandes) + 2), 5))
    x = np.arange(len(grandes))
    ax.bar(x - .2, dens_b, .4, color="#b8435a", label="aserción (demonstrate, confirm, establish…)")
    ax.bar(x + .2, dens_h, .4, color="#1b6ca8", label="atenuación (suggest, may, likely…)")
    ax2 = ax.twinx()
    razon = dens_b / np.maximum(dens_b + dens_h, 1e-9)
    ax2.plot(x, razon, "k--o", ms=4, label="proporción de aserción")
    ax2.set_ylim(0, 1); ax2.set_ylabel("aserción / (aserción + atenuación)")
    n_sig = collections.Counter(g for g, _ in signif)
    for i, g in enumerate(grandes):
        if n_sig[g]:
            ax.text(i, max(dens_b[i], dens_h[i]) + .15, f"«signif.» ×{n_sig[g]}", ha="center", fontsize=7, color="#8c6d31")
    ax.set_xticks(x); ax.set_xticklabels(grandes, rotation=0)
    ax.set_ylabel("marcadores por 1000 palabras")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8, frameon=False)
    ax.set_title("8 · Calibración de afirmaciones por sección (léxico adaptado de Hyland, 2005)\n"
                 "en marrón: usos de «significant/significativo», que un revisor puede leer como significancia estadística")
    ax.spines[["top"]].set_visible(False)
    guardar(fig, f"{out}/fig08_calibracion.png")

# ============================================================================ E. consistencia de cifras (figura 9)
NUM = r"[-−]?\d+(?:[.,]\d+)?"
MULT = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "diez": 10}

def aflotante(s):
    try:
        return float(s.replace("−", "-").replace(",", "."))
    except ValueError:
        return None

def analisis_cifras(doc, out, R, limpiar):
    pares = []   # (a, b, etiqueta, fuente)
    for t in doc["tablas"]:
        grupo = ""
        encabezado = ""
        for fila in re.split(r"\\\\", t["tex"]):
            fila = re.sub(r"\\(toprule|midrule|bottomrule|hline|endfirsthead|endhead|endfoot|cline\{[^}]*\})", "", fila)
            celdas = [limpiar(c) for c in fila.split("&")]
            celdas = [c for c in celdas if c != ""]
            if not celdas:
                continue
            if len(celdas) == 1:
                grupo = celdas[0]
                continue
            nums = [aflotante(c) for c in celdas[1:] if re.fullmatch(NUM, c.strip())]
            if not encabezado and not nums:
                encabezado = " / ".join(celdas[1:])
            if len(nums) == 2:
                for a, b in itertools.combinations(nums, 2):
                    pares.append((a, b, f"{celdas[0]} [{grupo}]".replace(" []", ""), f"tabla ({principal(t['sec'])})"))
    for i, p, o, acum in oraciones_doc(doc):
        for m in re.finditer(rf"from ({NUM})\s*\S*\s+to ({NUM})|({NUM})\s*\S*\s+(?:vs\.?|versus|against|instead of|frente a|contra)\s+({NUM})|de ({NUM})\s*\S*\s+a ({NUM})", o["texto"]):
            g = [x for x in m.groups() if x]
            a, b = aflotante(g[0]), aflotante(g[1])
            if a is not None and b is not None:
                pares.append((a, b, o["texto"][:70], f"texto ({principal(p['sec'])})"))
    afirm = []
    for i, p, o, acum in oraciones_doc(doc):
        t = o["texto"]
        if not re.search(r"reduc|decreas|increas|improv|lower|higher|drop|less|more|fold|times|mejor|aument|disminu|menor|mayor|veces", t, re.I):
            continue
        for m in re.finditer(rf"({NUM})\s*%", t):
            afirm.append({"sec": p["sec"], "tipo": "%", "valor": aflotante(m.group(1)), "texto": t})
        for m in re.finditer(r"\b(two|three|four|five|six|ten|dos|tres|cuatro|cinco|diez)[- ]?(fold|times|veces)\b|\b(\d+(?:\.\d+)?)[- ]?(fold|times|veces)\b", t, re.I):
            v = MULT.get((m.group(1) or "").lower()) or aflotante(m.group(3) or "")
            if v:
                afirm.append({"sec": p["sec"], "tipo": "x", "valor": v, "texto": t})
    stop = set("""the of and in to a for with by on is are at as from this that de la el en y los las del table figure
        section shown both value values whole than per approximately about roughly around aproximadamente cerca""".split())
    for af in afirm:
        cambio = r"reduc|decreas|increas|improv|lower|higher|drop|less|more|fold|times|mejor|aument|disminu|menor|mayor|veces|maxim|minim"
        raiz = lambda txt: {w.lower()[:5] for w in re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñ]{3,}", txt)
                            if w.lower() not in stop and not re.match(cambio, w.lower())}
        pal = raiz(af["texto"])
        mejores = []
        for a, b, etq, fuente in pares:
            if a == 0 or b == 0:
                continue
            if af["tipo"] == "%":
                cands = [abs(a - b) / abs(a) * 100, abs(a - b) / abs(b) * 100]
                err = min(abs(c - af["valor"]) for c in cands)
                ok = err <= max(1.0, .05 * af["valor"])
                calc = min(cands, key=lambda c: abs(c - af["valor"]))
            else:
                calc = max(abs(a), abs(b)) / min(abs(a), abs(b))
                ok = abs(calc - af["valor"]) <= .15 * af["valor"]
            if ok:
                solap = len(pal & raiz(etq))
                mejores.append((solap, etq, fuente, calc, a, b))
        mejores.sort(key=lambda x: (-x[0], abs(x[3] - af["valor"])))
        vistos_ = set()
        mejores = [m_ for m_ in mejores if not (m_[1] in vistos_ or vistos_.add(m_[1]))]
        af["respaldo"] = mejores[:3]
        af["estado"] = "respaldada" if mejores and mejores[0][0] > 0 else ("coincidencia solo numérica" if mejores else "no reproducida")
    # cifras recurrentes con unidad (desde el LaTeX original)
    rec = collections.defaultdict(lambda: collections.defaultdict(list))
    for p in doc["parrafos"]:
        for m in re.finditer(r"\\(?:qty|SI)(?:\[[^\]]*\])?\{([^{}]+)\}\{([^{}]+)\}", p["tex"]):
            v = aflotante(m.group(1))
            if v is not None and (abs(v) >= 100 or "." in m.group(1)):
                u = re.sub(r"\\|\{|\}|per", "", m.group(2)).strip()
                rec[(v, u)][principal(p["sec"])].append(p["texto"][:60])
    recurrentes = sorted([(k, v) for k, v in rec.items() if len(v) >= 2], key=lambda x: -len(x[1]))
    R["cifras"] = {"afirmaciones": afirm, "recurrentes": recurrentes, "n_pares": len(pares)}

    fig, (ax, axr) = plt.subplots(1, 2, figsize=(15, max(4, .45 * max(len(afirm), 6) + 2)), gridspec_kw={"width_ratios": [1.2, 1]})
    col = {"respaldada": "#3a9d5d", "coincidencia solo numérica": "#e07b39", "no reproducida": "#b8435a"}
    for k, af in enumerate(afirm):
        ax.scatter(af["valor"], k, marker="|", s=250, color="black", zorder=3)
        if af["respaldo"]:
            ax.scatter(af["respaldo"][0][3], k, s=70, color=col[af["estado"]], zorder=4)
        else:
            ax.scatter(af["valor"], k, s=70, facecolor="white", edgecolor=col[af["estado"]], lw=1.5, zorder=4)
    ax.set_yticks(range(len(afirm)))
    ax.set_yticklabels([f"{af['sec']}: {af['valor']:g}{'%' if af['tipo']=='%' else '×'} · " + af["texto"][:45] + "…" for af in afirm], fontsize=7)
    ax.invert_yaxis(); ax.set_xlabel("valor declarado (|) y valor recalculado (●)")
    for e, c in col.items():
        ax.scatter([], [], color=c, label=e)
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("9a · Afirmaciones de cambio relativo (%, ×) y su respaldo en tablas o texto")
    grandes = R["estructura"]["grandes"]
    top = recurrentes[:18]
    for k, ((v, u), secs) in enumerate(top):
        for g in secs:
            if g in grandes:
                axr.scatter(grandes.index(g), k, s=40 + 25 * len(secs[g]), color="#7b5ea7")
    axr.set_yticks(range(len(top))); axr.set_yticklabels([f"{v:g} {u}" for (v, u), _ in top], fontsize=8)
    axr.set_xticks(range(len(grandes))); axr.set_xticklabels(grandes)
    axr.invert_yaxis(); axr.grid(alpha=.3)
    axr.set_title("9b · Cifras con unidad repetidas en varias secciones\n(verificar que se describan igual en todas)")
    guardar(fig, f"{out}/fig09_cifras.png")

# ============================================================================ F. movimientos retóricos de la introducción (figura 10)
def analisis_movidas(doc, out, R, lex):
    intro = next((s["id"] for s in doc["secciones"] if s["id"] not in ("Resumen", "Preliminar") and not s["excluida"]
                  and re.search(r"intro", s["titulo"], re.I)), None)
    if intro is None:
        intro = next((s["id"] for s in doc["secciones"] if s["id"] not in ("Resumen", "Preliminar") and not s["excluida"]), None)
    pars = [p for p in doc["parrafos"] if principal(p["sec"]) == principal(intro or "")]
    seq = []
    for k, p in enumerate(pars):
        cita_par = bool(re.search(r"\\cite", p["tex"]))
        # asignar citas a oraciones aproximando por orden en el LaTeX
        oraciones_tex = re.split(r"(?<=[.!?])\s+(?=[A-Z\\])", p["tex"])
        for j, o in enumerate(p["oraciones"]):
            t = o["texto"]
            ot = oraciones_tex[j] if j < len(oraciones_tex) else ""
            mov = 0
            for m_ in (3, 2, 1):
                if re.search(lex["movidas"][m_], t, re.I):
                    mov = m_
                    break
            if mov == 0 and "\\cite" in ot:
                mov = 1
            seq.append({"par": k, "mov": mov, "texto": t})
    R["movidas"] = {"seq": seq, "intro": intro}
    if not seq:
        return
    nombres = {1: "M1 establecer el territorio", 2: "M2 señalar el vacío", 3: "M3 ocupar el vacío", 0: "sin marca clara"}
    colores = {1: "#8fb8de", 2: "#e07b39", 3: "#3a9d5d", 0: "#e6e6e6"}
    fig, ax = plt.subplots(figsize=(13, 2.8))
    for i, s in enumerate(seq):
        ax.add_patch(plt.Rectangle((i, 0), .95, 1, color=colores[s["mov"]]))
        if i and seq[i - 1]["par"] != s["par"]:
            ax.axvline(i - .025, color="black", lw=1.5)
    for k in sorted({s["par"] for s in seq}):
        xs = [i for i, s in enumerate(seq) if s["par"] == k]
        ax.text(np.mean(xs) + .5, 1.12, f"§{k+1}", ha="center", fontsize=9)
    ax.set_xlim(0, len(seq)); ax.set_ylim(0, 1.3); ax.set_yticks([])
    ax.set_xlabel("oraciones de la introducción, en orden (líneas negras = cambio de párrafo)")
    for m_, c in colores.items():
        ax.add_patch(plt.Rectangle((0, 0), 0, 0, color=c, label=nombres[m_]))
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.35), ncol=4, frameon=False, fontsize=8)
    ax.set_title("10 · Movimientos retóricos de la introducción (modelo CARS de Swales; clasificación por reglas, verificar a mano)")
    for sp in ax.spines.values():
        sp.set_visible(False)
    guardar(fig, f"{out}/fig10_movimientos.png")

# ============================================================================ G. posicionamiento frente a la literatura (figura 11)
def descargar_resumenes(refs, cache):
    import requests, time, html
    res = json.load(open(cache)) if os.path.exists(cache) else {}
    for k, r in refs.items():
        if k in res or not r.get("doi"):
            continue
        texto = None
        try:
            q = requests.get(f"https://api.semanticscholar.org/graph/v1/paper/DOI:{r['doi']}", params={"fields": "abstract"}, timeout=15)
            if q.ok:
                texto = q.json().get("abstract")
            time.sleep(1.1)
            if not texto:
                q = requests.get(f"https://api.crossref.org/works/{r['doi']}", timeout=15)
                if q.ok:
                    a = q.json()["message"].get("abstract")
                    texto = html.unescape(re.sub(r"<[^>]+>", " ", a)) if a else None
        except Exception as e:
            print(f"  aviso: no se pudo consultar {k}: {e}")
        if texto:
            res[k] = re.sub(r"\s+", " ", texto).strip()
            print(f"  resumen obtenido: {k}")
    json.dump(res, open(cache, "w"), indent=1, ensure_ascii=False)
    return res

def analisis_posicionamiento(doc, out, R, refs, resumenes, titulo, idioma):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    from sklearn.manifold import MDS
    citadas = collections.defaultdict(set)
    for s in doc["secciones"]:
        for c in s["citas"]:
            citadas[c].add(principal(s["id"]))
    tit_sec = {s["id"]: s["titulo"] for s in doc["secciones"]}
    discusion = {g for g in R["estructura"]["grandes"] if re.search(r"result|discus|conclu|resultado|discusi", tit_sec.get(g, ""), re.I)}
    claves = [k for k in refs if k in citadas or k in resumenes]
    if len(claves) < 3:
        R["posicionamiento"] = None
        return
    textos, fuente = [], {}
    for k in claves:
        if resumenes.get(k):
            textos.append(refs[k].get("title", "") + ". " + resumenes[k]); fuente[k] = "resumen"
        elif refs[k].get("abstract"):
            textos.append(refs[k].get("title", "") + ". " + refs[k]["abstract"]); fuente[k] = "resumen"
        else:
            textos.append(refs[k].get("title", k)); fuente[k] = "título"
    propio = (titulo + ". " + doc["resumen"]).strip()
    docs = [propio] + textos
    X = TfidfVectorizer(stop_words=palabras_vacias(idioma), sublinear_tf=True, ngram_range=(1, 2), min_df=1).fit_transform(docs)
    if len(docs) >= 8:
        X = TruncatedSVD(n_components=min(10, len(docs) - 1), random_state=0).fit_transform(X)
    X = normalize(X)
    S = np.clip(np.asarray(X @ X.T), 0, 1)
    sim = S[0, 1:]
    D = 1 - S
    np.fill_diagonal(D, 0)
    xy = MDS(n_components=2, dissimilarity="precomputed", random_state=0, normalized_stress="auto").fit_transform(D)
    def clase(k):
        if not citadas.get(k):
            return "no citada en el texto"
        return "citada en resultados/discusión/conclusiones" if citadas[k] & discusion else "citada solo antes de resultados"
    col = {"citada en resultados/discusión/conclusiones": "#3a9d5d", "citada solo antes de resultados": "#e07b39", "no citada en el texto": "#999999"}
    orden = np.argsort(sim)[::-1]
    R["posicionamiento"] = {"ranking": [(claves[i], float(sim[i]), clase(claves[i]), fuente[claves[i]], refs[claves[i]].get("title", "")) for i in orden],
                            "n_resumen": sum(v == "resumen" for v in fuente.values()), "n": len(claves)}
    fig, (ax, axb) = plt.subplots(1, 2, figsize=(15, 7), gridspec_kw={"width_ratios": [1.1, 1]})
    for i, k in enumerate(claves):
        ax.scatter(*xy[i + 1], s=80, color=col[clase(k)], marker="o" if fuente[k] == "resumen" else "s", edgecolor="black", lw=.4)
        ax.annotate(k, xy[i + 1], textcoords="offset points", xytext=(4, 4), fontsize=7)
    ax.scatter(*xy[0], s=320, marker="*", color="#b8435a", edgecolor="black", zorder=5)
    ax.annotate("ESTE ARTÍCULO", xy[0], textcoords="offset points", xytext=(6, -12), fontsize=9, weight="bold", color="#b8435a")
    for c, cc in col.items():
        ax.scatter([], [], color=cc, label=c)
    ax.scatter([], [], marker="s", color="white", edgecolor="black", label="solo título disponible")
    ax.legend(loc="best", fontsize=8, frameon=False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("11a · Mapa semántico (MDS sobre 1 − similitud coseno)\ncercanía = contenido parecido al resumen del artículo")
    top = orden[:15]
    axb.barh([claves[i] for i in top][::-1], sim[top][::-1], color=[col[clase(claves[i])] for i in top][::-1])
    axb.set_xlabel("similitud con el resumen del artículo")
    axb.set_title("11b · Referencias más cercanas: las verdes ya se discuten con los resultados")
    axb.spines[["top", "right"]].set_visible(False)
    guardar(fig, f"{out}/fig11_posicionamiento.png")

# ============================================================================ informe
def md_tabla(cab, filas):
    if not filas:
        return "_Sin hallazgos._\n"
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    return "| " + " | ".join(cab) + " |\n|" + "---|" * len(cab) + "\n" + "".join("| " + " | ".join(esc(c) for c in f) + " |\n" for f in filas)

def informe(doc, R, out, nombre):
    E = R["estructura"]
    L = []
    w = L.append
    w(f"# Informe de análisis: `{nombre}`\n")
    w(f"{len(doc['parrafos'])} párrafos de prosa, {E['total']} palabras, {len([s for s in doc['secciones'] if not s['excluida']])} secciones analizadas. "
      "Todas las métricas son indicadores para orientar la revisión, no veredictos: cada hallazgo debe confirmarse leyendo el pasaje.\n")

    w("## 1. Estructura y cohesión (figuras 1 a 5)\n")
    w("**Qué buscar.** Bloques oscuros en la diagonal de las figuras 2 y 3 (secciones cohesionadas), similitud alta entre introducción y conclusiones (el argumento cierra), "
      "y una conexión visible entre resultados e introducción (los resultados dialogan con el problema planteado).\n")
    filas = []
    for g in E["grandes"]:
        coh = E["cohesion"][g]
        filas.append((g, E["palabras"][g], f"{100*E['palabras'][g]/E['total']:.0f} %", f"{coh:.2f}" if coh is not None else "—", R["refs"]["citas"].get(g, 0)))
    w(md_tabla(["Sección", "Palabras", "% del texto", "Cohesión interna", "Citas"], filas))
    cohs = [(g, c) for g, c in E["cohesion"].items() if c is not None]
    if cohs:
        med = np.median([c for _, c in cohs])
        bajas = [g for g, c in cohs if c < .6 * med and E["palabras"][g] > .12 * E["total"]]
        if bajas:
            w(f"\n**Atención:** las secciones {', '.join(bajas)} son extensas y tienen cohesión interna baja respecto de la mediana ({med:.2f}); suelen mezclar diseño, justificación y discusión.\n")
    g = E["grandes"]
    concl = [x for x in g if es_conclusion(x, doc)]
    res = [x for x in g if re.search(r"result|discus|resultado", next((s["titulo"] for s in doc["secciones"] if s["id"] == x), ""), re.I)]
    if "Resumen" in g and concl:
        w(f"- Similitud resumen ↔ conclusiones: **{E['M'][g.index('Resumen'), g.index(concl[0])]:.2f}**.")
    if res and len(g) > 1:
        intro = g[1] if g[0] == "Resumen" else g[0]
        w(f"- Similitud resultados ↔ introducción: **{E['M'][g.index(res[0]), g.index(intro)]:.2f}**.")
    w(f"- Coherencia local media entre párrafos consecutivos: {R['coherencia']['media']:.2f}. Transiciones más débiles dentro de una misma sección:")
    for i, sid, v, t in R["coherencia"]["debiles"]:
        w(f"  - p{i}→p{i+1} (sección {sid}, sim = {v:.2f}): «{t}…»")
    red = R["red"]
    w(f"\n**Red de conceptos** (modularidad Q = {red['Q']:.2f}):")
    for i, c in enumerate(red["comms"]):
        w(f"- C{i+1}: {', '.join(c[:10])}")
    w(f"- Conceptos puente (mayor intermediación): {', '.join(f'{a} ({b:.2f})' for a, b in red['puentes'][:5])}.")
    if red["perifericos"]:
        w(f"- Conceptos periféricos (una sola conexión; revisar si alguno es central para el argumento): {', '.join(red['perifericos'][:10])}.")
    if "hilo" in R:
        h = R["hilo"]
        if h["resumen_sin_conclusion"]:
            w(f"- En el resumen pero no en las conclusiones: {', '.join(h['resumen_sin_conclusion'])}.")
        if h["conclusion_sin_resumen"]:
            w(f"- En las conclusiones pero no en el resumen: {', '.join(h['conclusion_sin_resumen'])}.")
        if h["interrumpidos"]:
            w(f"- Conceptos que desaparecen durante varias secciones y reaparecen: {', '.join(h['interrumpidos'])}.")
    rf = R["refs"]
    w("\n**Referencias cruzadas:**")
    w(f"- Etiquetas nunca referenciadas: {', '.join(rf['sin_referenciar']) or 'ninguna'}.")
    w(f"- Referencias a etiquetas inexistentes: {', '.join(rf['inexistentes']) or 'ninguna'}.")
    if rf["adelante"]:
        w(f"- Referencias hacia adelante fuera de la introducción: " + "; ".join(f"{a} → {b} (definida en {c})" for a, b, c in rf["adelante"]) + ".")
    sin_cita = [x for x in res + concl if rf["citas"].get(x, 0) == 0]
    if sin_cita:
        w(f"- Secciones de resultados/conclusiones sin citas bibliográficas: {', '.join(sin_cita)} (la discusión no se contrasta con la literatura).")
    w("\n![](fig01_red_conceptos.png)\n![](fig02_similitud_parrafos.png)\n![](fig03_similitud_secciones.png)\n![](fig04_hilo_conceptos.png)\n![](fig05_referencias.png)\n")

    N = R["notacion"]
    w("## 2. Notación, terminología y siglas (figura 6)\n")
    w("**Qué buscar.** Cada símbolo y cada término deberían escribirse de una sola forma, y todo símbolo usado debería estar en la nomenclatura.\n")
    w("Algunas diferencias pueden ser intencionales (dos símbolos distintos, o un adjetivo compuesto con guion frente al sustantivo sin guion); "
      "lo importante es que cada variante sea una decisión y no un descuido.\n")
    w(md_tabla(["Tipo", "Variantes"], [(t, d) for t, d, _ in N["hallazgos"]] + [(t, d) for t, d, _ in N["terminos"]]))
    if N["hay_nom"]:
        w(f"\n**Símbolos usados que no figuran en la nomenclatura** (índices numéricos normalizados a *i*; revisar, algunos pueden ser auxiliares legítimos):\n")
        w(md_tabla(["Símbolo", "Apariciones", "Secciones"], [(f"`{a}`", b, ", ".join(c)) for a, b, c in N["no_declarados"]]))
        if N["no_usados"]:
            w(f"\n**Declarados en la nomenclatura pero no encontrados en el texto:** {', '.join(f'`{x}`' for x in N['no_usados'])}.\n")
    else:
        w("\n_No se encontró sección de nomenclatura; se omite la verificación de símbolos declarados._\n")
    w("\n**Siglas** (el resumen se trata como ámbito aparte):\n")
    w(md_tabla(["Sigla", "Situación", "Nº", "Sección"], N["siglas"]))
    w("\n![](fig06_notacion.png)\n")

    Lm = R["limitaciones"]
    w("## 3. Limitaciones y trabajo futuro (figura 7)\n")
    w("**Qué buscar.** Que las limitaciones estén concentradas (idealmente en la discusión o en una subsección propia) y que las conclusiones recojan todos los temas, no solo algunos.\n")
    w(f"{len(Lm['items'])} declaraciones agrupadas en {len(Lm['grupos'])} temas; "
      f"{sum(1 for g in Lm['grupos'] if not g['recogido'])} temas no aparecen en las conclusiones.\n")
    w(md_tabla(["Tema (términos clave)", "Nº", "Secciones", "¿En conclusiones?"],
               [(g["nombre"], g["n"], ", ".join(g["secciones"]), "sí" if g["recogido"] else "**no**") for g in Lm["grupos"]]))
    w("\n<details><summary>Oraciones detectadas</summary>\n")
    for it in Lm["items"]:
        w(f"- [{it['sec']} · {it['cat']}] {it['texto']}")
    w("\n</details>\n\n![](fig07_limitaciones.png)\n")

    Cb = R["calibracion"]
    w("## 4. Calibración de afirmaciones (figura 8)\n")
    w("**Qué buscar.** La proporción de aserción suele subir en resultados y conclusiones, lo cual es normal; el problema aparece cuando una sección afirma con fuerza y, a la vez, declara limitaciones que debilitan esa afirmación.\n")
    for g, ejemplos, nlim in Cb["tension"]:
        w(f"- **Posible tensión en {g}**: {nlim} declaración(es) de limitación junto a afirmaciones fuertes como:")
        for pal, t in ejemplos:
            w(f"  - ({', '.join(pal)}) «{t}»")
    if Cb["significativo"]:
        w(f"\n«Significant/significativo» aparece {len(Cb['significativo'])} veces sin prueba estadística asociada detectada; considerar «considerable», «large» o «marked» cuando no se refiere a significancia estadística.\n")
    w("\n![](fig08_calibracion.png)\n")

    Cf = R["cifras"]
    w("## 5. Consistencia de cifras (figura 9)\n")
    w("**Qué buscar.** Que cada porcentaje o factor declarado pueda recalcularse desde una tabla o desde las cifras del texto.\n")
    w(md_tabla(["Sección", "Declarado", "Estado", "Recalculado desde", "Oración"],
               [(a["sec"], f"{a['valor']:g}{'%' if a['tipo']=='%' else '×'}", a["estado"],
                 ("; ".join(f"{r[1]} ({r[4]:g} → {r[5]:g} = {r[3]:.1f})" for r in a["respaldo"] if r[0] > 0 or r is a["respaldo"][0]) if a["respaldo"] else "—"),
                 a["texto"][:90] + "…") for a in Cf["afirmaciones"]]))
    if Cf["recurrentes"]:
        w("\n**Cifras con unidad que se repiten en varias secciones** (verificar que se describan igual):\n")
        w(md_tabla(["Valor", "Secciones"], [(f"{v:g} {u}", ", ".join(sorted(s))) for (v, u), s in Cf["recurrentes"][:20]]))
    w("\n![](fig09_cifras.png)\n")

    Mv = R["movidas"]
    w("## 6. Movimientos retóricos de la introducción (figura 10)\n")
    w("**Qué buscar.** La secuencia típica es M1 → M2 → M3: territorio con citas, luego un vacío formulado con nitidez, y finalmente la contribución que responde a ese vacío. "
      "Un vacío formulado en varios párrafos separados, o una contribución que no retoma los términos del vacío, debilita la introducción. Esta clasificación es heurística.\n")
    if Mv["seq"]:
        pars_m2 = sorted({s["par"] + 1 for s in Mv["seq"] if s["mov"] == 2})
        pars_m3 = sorted({s["par"] + 1 for s in Mv["seq"] if s["mov"] == 3})
        w(f"- Párrafos con marcas de vacío (M2): {pars_m2}. Párrafos con marcas de contribución (M3): {pars_m3}.")
        if len(pars_m2) > 2:
            w("- El vacío se formula en varios párrafos; conviene concentrarlo en uno, justo antes de la contribución.")
        w("\n<details><summary>Oraciones M2 (vacío)</summary>\n")
        for s in Mv["seq"]:
            if s["mov"] == 2:
                w(f"- §{s['par']+1}: {s['texto']}")
        w("\n</details>\n")
    w("\n![](fig10_movimientos.png)\n")

    Ps = R.get("posicionamiento")
    w("## 7. Posicionamiento frente a la literatura (figura 11)\n")
    if Ps:
        w(f"Comparación del resumen del artículo con {Ps['n']} referencias ({Ps['n_resumen']} con resumen, el resto solo con título; "
          "con solo títulos la estimación es gruesa). **Qué buscar:** las referencias más cercanas a tu trabajo deberían aparecer en la discusión, contrastadas con tus resultados.\n")
        w(md_tabla(["Referencia", "Similitud", "Dónde se cita", "Base", "Título"], [(k, f"{s:.2f}", c, f, t[:70]) for k, s, c, f, t in Ps["ranking"][:12]]))
        cand = [k for k, s, c, f, t in Ps["ranking"][:8] if c != "citada en resultados/discusión/conclusiones"]
        if cand:
            w(f"\n**Candidatas para contrastar en la discusión:** {', '.join(cand)}.\n")
        w("\n![](fig11_posicionamiento.png)\n")
    else:
        w("_Se requiere un archivo .bib con al menos tres referencias citadas._\n")
    open(f"{out}/informe.md", "w", encoding="utf-8").write("\n".join(L))

# ============================================================================ principal
def main():
    global P_LEX
    ap = argparse.ArgumentParser(description="Análisis estructural y de consistencia de un artículo LaTeX.")
    ap.add_argument("tex")
    ap.add_argument("--bib")
    ap.add_argument("--idioma", default="en", choices=list(LEX))
    ap.add_argument("--sinonimos")
    ap.add_argument("--resumenes")
    ap.add_argument("--buscar-resumenes", action="store_true")
    ap.add_argument("--salida")
    a = ap.parse_args()
    P_LEX = LEX[a.idioma]
    out = a.salida or f"analisis_{os.path.splitext(os.path.basename(a.tex))[0]}"
    os.makedirs(out, exist_ok=True)
    print("1/8 Leyendo y segmentando el LaTeX…")
    tex = leer_tex(a.tex)
    limpiar = Limpiador()
    doc = segmentar(tex, limpiar)
    m = re.search(r"\\title(?:\[[^\]]*\])?\{", tex)
    titulo = limpiar(balance(tex, m.end() - 1)[0]) if m else ""
    print(f"    {len(doc['parrafos'])} párrafos, {len(doc['secciones'])} secciones, {len(doc['tablas'])} tablas")
    print("2/8 Procesando el lenguaje (spaCy)…")
    P = Procesador(a.idioma, json.load(open(a.sinonimos)) if a.sinonimos else None)
    procesar(doc, P)
    R = {}
    print("3/8 Estructura, red de conceptos y referencias…"); analisis_estructura(doc, out, R)
    print("4/8 Notación, terminología y siglas…");          analisis_notacion(doc, out, R, a.idioma)
    print("5/8 Limitaciones y trabajo futuro…");             analisis_limitaciones(doc, out, R, P.lex)
    print("6/8 Calibración de afirmaciones…");               analisis_calibracion(doc, out, R, P.lex)
    print("7/8 Cifras y movimientos retóricos…");            analisis_cifras(doc, out, R, limpiar); analisis_movidas(doc, out, R, P.lex)
    print("8/8 Posicionamiento frente a la literatura…")
    refs = leer_bib(a.bib)
    resumenes = json.load(open(a.resumenes)) if a.resumenes else {}
    if a.buscar_resumenes and refs:
        resumenes.update(descargar_resumenes(refs, f"{out}/resumenes_descargados.json"))
    analisis_posicionamiento(doc, out, R, refs, resumenes, titulo, a.idioma)
    informe(doc, R, out, os.path.basename(a.tex))
    print(f"\nListo: {out}/informe.md y {len([f for f in os.listdir(out) if f.endswith('.png')])} figuras.")

P_LEX = LEX["en"]
if __name__ == "__main__":
    main()