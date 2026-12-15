import glob, json, random, re, os, sys
sys.path.insert(0, '/home/claude/sdc')
from areas import AREAS

random.seed(7)
NIV = {"1": "Fácil", "2": "Moderada", "3": "Intermediária", "4": "Difícil", "5": "Muito difícil"}

# ---------- perguntas ----------
dados = []
for ai, (nome, temas) in enumerate(AREAS, 1):
    perg = []
    for ti, tema in enumerate(temas, 1):
        f = f'/home/claude/sdc/q/{ai:02d}-{ti:02d}.txt'
        if not os.path.exists(f):
            continue
        for l in open(f, encoding='utf-8'):
            l = l.rstrip('\n')
            if not l.strip() or l.startswith('#'):
                continue
            n, p, c, e1, e2, e3, exp = l.split('|')
            alts = [c, e1, e2, e3]
            random.shuffle(alts)
            letras = "ABCD"
            perg.append({"nivel": NIV[n], "tema": tema, "pergunta": p,
                         "alternativas": dict(zip(letras, alts)),
                         "correta": letras[alts.index(c)], "explicacao": exp})
    dados.append({"nome": nome, "temas": temas, "perguntas": perg})

# ---------- app ----------
t = open('/home/claude/show-de-sst/index.html', encoding='utf-8').read()

def R(a, b, n=1):
    global t
    assert t.count(a) >= 1, a[:80]
    t = t.replace(a, b) if n == 0 else t.replace(a, b, n)

def RX(pat, rep):
    global t
    t2, k = re.subn(pat, rep, t, count=1, flags=re.S)
    assert k == 1, pat[:80]
    t = t2

R('<title>Show de SST</title>', '<title>Show de Conhecimento</title>')
RX(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="Jogo de perguntas e respostas no estilo Show do Milhão de conhecimentos gerais para adultos, com 14 áreas como língua portuguesa, matemática, ciências, história, geografia, astronomia, física e inglês. O jogador marca a alternativa, confirma, ouve o som de acerto ou erro e lê uma explicação curta. Visual de palco azul-noite e dourado, instalável e offline.">')
R('<meta name="apple-mobile-web-app-title" content="Show de SST">', '<meta name="apple-mobile-web-app-title" content="Show de Conhecimento">')

# selo: interrogação no lugar do capacete
RX(r'<path d="M18 36a14 14 0 0 1 28 0z".*?</text>',
   '<text x="32" y="45" text-anchor="middle" font-family="Anton,Impact,sans-serif" font-size="30" fill="url(#g)">?</text>')
R('<div><h1>Show de SST</h1></div>', '<div><h1>Show de Conhecimento</h1></div>')

# menu
RX(r'<main id="menu">.*?</main>', '''<main id="menu">
    <section class="hero">
      <div class="kicker">Vale um milhão:</div>
      <h2>Show de Conhecimento</h2>
      <p>Escolha uma área ou encare o modo misto, com perguntas sorteadas entre todas as áreas disponíveis. Dificuldade crescente, sem ajudas: errou, perdeu tudo. Depois de cada resposta, uma explicação curta.</p>
    </section>
    <div class="modos" style="margin-top:22px">
      <button class="modo destaque" id="btnMisto" type="button">
        <span class="tag">Modo misto</span>
        <h3>Todas as áreas</h3>
        <p id="infoMisto"></p>
      </button>
      <button class="modo" id="btnIrAreas" type="button">
        <span class="tag">Por área</span>
        <h3>Escolher uma área</h3>
        <p>50 perguntas sorteadas entre os temas da área, das mais fáceis às mais difíceis. A ordem das perguntas e das alternativas muda a cada partida.</p>
      </button>
    </div>
    <div class="secao-titulo" id="ancoraAreas" style="margin-top:26px"><h3>Áreas do conhecimento</h3><span id="totalAreas"></span></div>
    <div class="normas" id="areas" style="margin-top:14px"></div>
  </main>''')
R('.norma .tipo{', '.norma:disabled{opacity:.45;cursor:default;transform:none}.norma .sigla.area{font-size:1.25em;line-height:1.15}\n.norma .tipo{')
R('<footer>SETT – Segurança do Trabalho e Treinamentos · Material didático. Não substitui o texto oficial das normas publicadas.</footer>',
  '<footer>Show de Conhecimento · Material educativo para diversão e aprendizado.</footer>')

# dados
i = t.index('const BANCOS = ['); j = t.index('\n/* ===================== Configuração')
s = json.dumps(dados, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
t = t[:i] + 'const AREAS = ' + s + ';\n' + t[j:]

# menu JS
RX(r'function montarMenu\(\) \{.*?\n\}\nfunction irMenu', '''function montarMenu() {
  const prontas = AREAS.filter(a => a.perguntas.length);
  const total = prontas.reduce((s, a) => s + a.perguntas.length, 0);
  $("infoMisto").textContent = `${prontas.length} área${prontas.length > 1 ? "s" : ""} disponível${prontas.length > 1 ? "is" : ""} · ${total.toLocaleString("pt-BR")} perguntas no banco · 50 sorteadas por partida.`;
  $("totalAreas").textContent = `${prontas.length} de ${AREAS.length} disponíveis`;
  const box = $("areas"); box.innerHTML = "";
  AREAS.forEach((a, i) => {
    const pronta = a.perguntas.length > 0;
    const recorde = store.get("recorde:area" + i, 0);
    const el = document.createElement("button");
    el.type = "button"; el.className = "norma"; el.disabled = !pronta;
    el.innerHTML = `<span class="tipo"></span><span class="sigla area"></span><span class="tit"></span>
      <span class="meta"><span></span><span></span></span>`;
    el.querySelector(".tipo").textContent = "Área " + (i + 1);
    el.querySelector(".sigla").textContent = a.nome;
    el.querySelector(".tit").textContent = a.temas.length + " temas";
    const m = el.querySelectorAll(".meta span");
    m[0].textContent = pronta ? a.perguntas.length + " perguntas" : "Em breve";
    m[1].textContent = pronta ? "Recorde: " + moeda(recorde) : "";
    el.title = a.temas.join(" · ");
    if (pronta) el.addEventListener("click", () => iniciar(i));
    box.appendChild(el);
  });
}
function irMenu''')

# partida
RX(r'  const misto = typeof indice === "string".*?    chave = b\.sigla; titulo = b\.sigla;\n  \}\n  jogo = \{ indice, combinado: .*?\.sigla\),', '''  const misto = indice === "misto";
  const pool = misto ? AREAS.flatMap((a, k) => a.perguntas.map(q => ({ ...q, area: a.nome }))) : AREAS[indice].perguntas.map(q => ({ ...q, area: AREAS[indice].nome }));
  seq = NIVEIS.flatMap(n => misturar(pool.filter(q => q.nivel === n)).slice(0, POR_NIVEL_MISTO));
  chave = misto ? "misto" : "area" + indice;
  titulo = misto ? "Modo misto" : AREAS[indice].nome;
  jogo = { indice, combinado: false,''')
RX(r'  const org = jogo\.misto \? q\.origem.*?\n', '  $("origem").hidden = false; $("origem").textContent = jogo.misto ? q.area : q.tema;\n')
R('.replace(/\\b(NR|NPT)-(\\d)/g, "$1\\u2011$2").replace(/\\bNPT (\\d)/g, "NPT\\u00a0$1");', ';')
R('''  $("ref").innerHTML = `<div><span>Referência:</span> </div><blockquote></blockquote>`;
  $("ref").querySelector("div").append(q.referencia);
  $("ref").querySelector("blockquote").textContent = "“" + q.textoNorma + "”";''',
  '''  $("ref").innerHTML = `<div><span>Tema:</span> </div><blockquote class="exp"></blockquote>`;
  $("ref").querySelector("div").append(q.tema);
  $("ref").querySelector("blockquote").textContent = q.explicacao;''')
R('.ref blockquote{', '.ref blockquote.exp{font-style:normal}\n.ref blockquote{')
R('${jogo.misto ? " · " + q.origem : ""}', '${" · " + q.tema}')
RX(r'document\.querySelectorAll\("\.seg button"\).*?\n\$\("btnIrNormas"\).*?\n',
   '$("btnMisto").addEventListener("click", () => iniciar("misto"));\n$("btnIrAreas").addEventListener("click", () => $("ancoraAreas").scrollIntoView({ behavior: "smooth" }));\n')
R('"showsst:"', '"showconhecimento:"', 0)
R('function origemDe(q, b) {', 'function origemDe(q, b) { return b.sigla || ""; }\nfunction _origemAntiga(q, b) {')

RX(r'/\* =+\n   BANCOS DE PERGUNTAS.*?=+ \*/', '/* =====================================================================\n   AREAS: cada área tem nome, temas e perguntas {nivel, tema, pergunta,\n   alternativas {A,B,C,D}, correta, explicacao}. Gerado por build.py.\n   ===================================================================== */')
R('.norma:disabled{', '.norma:disabled:hover{transform:none;border-color:rgba(120,150,220,.35);background:rgba(10,26,69,.8)}.norma:disabled{')
os.makedirs('/home/claude/show-de-conhecimento', exist_ok=True)
open('/home/claude/show-de-conhecimento/index.html', 'w', encoding='utf-8').write(t)
tot = sum(len(a['perguntas']) for a in dados)
print('perguntas:', tot, '| áreas prontas:', sum(1 for a in dados if a['perguntas']), '| KB', len(t.encode()) // 1024)
