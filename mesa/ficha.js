// A tela das fichas: lista, criação, ficha de jogo e as janelas de escolha.
// As contas vêm prontas do programa. Aqui só se desenha, se pergunta e se rolam os dados.
"use strict";
let cat, personagens = [], ficha = null, aba = "Ataques";
const momentos = new Set(), abertos = new Set(), marcados = new Map();

const botao = (texto, onclick, className = "", props = {}) => el("button", {type: "button", textContent: texto, onclick, className, ...props});
const chip = (texto, tipo = "") => texto ? el("span", {className: "chip " + tipo, textContent: texto}) : null;
const fraco = texto => el("p", {className: "fraco", textContent: texto});
const chave = texto => texto.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const maiuscula = texto => texto.charAt(0).toUpperCase() + texto.slice(1);
const sinal = n => n ? (n > 0 ? "+" : "–") + Math.abs(n) : "";
const daMesa = id => id >= cat.homebrew_a_partir_de;

function dizer(texto, tipo = "bom") {
  const recado = aviso(maiuscula(texto), tipo);
  $("recados").append(recado);
  setTimeout(() => recado.remove(), tipo === "erro" ? 9000 : 6000);
}

// Uma parte que abre e fecha, e continua como estava quando a ficha é redesenhada.
function dobra(nome, resumo, ...filhos) {
  const caixa = el("details", {open: abertos.has(nome)}, el("summary", {}, ...resumo), ...filhos);
  caixa.addEventListener("toggle", () => caixa.open ? abertos.add(nome) : abertos.delete(nome));
  return caixa;
}

// Para o que não tem volta: o primeiro clique só pergunta.
function comCerteza(texto, onclick, className = "leve") {
  let certeza = false;
  return botao(texto, ev => {
    if (certeza) return onclick(ev);
    certeza = true;
    ev.target.textContent = "Tem certeza? Clique de novo";
    setTimeout(() => { certeza = false; ev.target.textContent = texto; }, 4000);
  }, className);
}

// Falar com o programa
async function fazer(o_que, dados = {}) {
  const r = await pedir("ficha/fazer", {id: ficha.id, o_que, dados, condicoes: [...momentos]});
  if (r.erro) return maiuscula(r.erro);
  ({ficha, personagens} = r);
  desenharFicha();
  if (r.recado) dizer(r.recado);
  return null;
}
async function agir(o_que, dados) {
  const erro = await fazer(o_que, dados);
  if (erro) dizer(erro, "erro");
}

// Dados
function dado(faces) {
  const limite = Math.floor(2 ** 32 / faces) * faces;
  let n;
  do n = crypto.getRandomValues(new Uint32Array(1))[0]; while (n >= limite);
  return n % faces + 1;
}
const varios = (quantos, faces) => Array.from({length: quantos}, () => dado(faces));
const textoDoTeste = (dados, bonus) => (dados >= 1 ? `${dados}d20` : `pior de ${2 - dados}d20`) + sinal(bonus);

function mostrarRolagem(titulo, total, detalhe, ...botoes) {
  const lugar = $("rolagens");
  if (lugar.hidden) lugar.replaceChildren(el("div", {className: "pe"}, botao("Limpar", () => { lugar.hidden = true; }, "leve")));
  lugar.hidden = false;
  lugar.children[0].after(el("div", {className: "rolagem"}, el("strong", {textContent: total}), el("div", {}, el("b", {textContent: titulo}),
    el("small", {textContent: detalhe}), botoes.filter(Boolean).length ? el("div", {className: "botoes"}, ...botoes.filter(Boolean)) : null)));
  while (lugar.children.length > 7) lugar.lastChild.remove();
  lugar.scrollTop = 0;
}
// Rola os d20, fica com o melhor e soma o bônus. Com menos de 1 dado, fica com o pior.
function rolarTeste(titulo, dados, bonus, nota = "", botoes = () => []) {
  const rolados = varios(dados >= 1 ? dados : 2 - dados, 20), natural = Math[dados >= 1 ? "max" : "min"](...rolados);
  mostrarRolagem(titulo, natural + bonus, [`dados: ${rolados.join(", ")}${bonus ? `, bônus ${sinal(bonus)}` : ""}`, nota].filter(Boolean).join(". "), ...botoes(natural));
}
function rolarPartes(titulo, partes) {
  let soma = 0;
  const textos = partes.map(({dados, mais, tipo, vezes = 1, sorteado}) => {
    const [quantos, faces] = (dados ?? "0d1").split("d").map(Number), rolados = varios(quantos, faces);
    const valor = (rolados.reduce((a, b) => a + b, 0) + mais) * vezes;
    soma += valor;
    return `${valor} de ${tipo}` + (dados ? ` (${dados}: ${rolados.join(", ")}${sinal(mais)}${vezes > 1 ? ` × ${vezes}` : ""})` : "") + (sorteado ? ", mais o dano sorteado" : "");
  });
  mostrarRolagem(titulo, Math.max(soma, 0), textos.join(" + "));
}

// Janelas
function janela(titulo, ...corpo) {
  const caixa = el("dialog", {className: "janela", ariaLabel: titulo});
  caixa.append(el("div", {className: "titulo"}, el("h2", {textContent: titulo}), botao("Fechar", () => caixa.close(), "leve")), ...corpo.filter(Boolean));
  caixa.addEventListener("close", () => caixa.remove());
  caixa.addEventListener("click", ev => { if (ev.target === caixa) caixa.close(); });
  document.body.append(caixa);
  caixa.showModal();
  return caixa;
}
// enviar devolve o erro, ou nada quando deu certo.
function perguntar({titulo, ajuda, campos, valores = {}, botao: nome = "Salvar", enviar, extra}) {
  const grupo = new Grupo(campos, valores), resultado = el("div");
  const form = el("form", {method: "dialog", noValidate: true}, ajuda ? fraco(ajuda) : null, grupo.el, resultado,
    el("div", {className: "acoes"}, el("button", {type: "submit", className: "principal", textContent: nome}), extra));
  const caixa = janela(titulo, form);
  form.addEventListener("submit", async ev => {
    ev.preventDefault();
    const erro = await enviar(grupo.ler());
    erro ? resultado.replaceChildren(aviso(erro, "erro")) : caixa.close();
  });
  return caixa;
}
// Uma lista com busca. itens: {nome, texto, detalhe, grupo, falta, sugerido, nova}. so: o que diz a caixa que esconde o resto.
// fora: a marca do que não é sugerido, quando ele aparece.
function escolherUm({titulo, ajuda, itens, so, fora, escolher}) {
  const busca = el("input", {type: "text", placeholder: "Buscar", ariaLabel: "Buscar"}), lista = el("div", {className: "opcoes"}), resultado = el("div");
  const grupos = [...new Set(itens.map(i => i.grupo).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  const grupo = el("select", {ariaLabel: "Tipo"}, new Option("Todos os tipos", ""), ...grupos.map(g => new Option(maiuscula(g), g)));
  const caixaSo = el("input", {type: "checkbox", checked: itens.some(i => i.sugerido && !i.falta?.length)});
  const caixa = janela(titulo, ajuda ? fraco(ajuda) : null, el("div", {className: "filtros"}, busca, grupos.length > 1 ? grupo : null,
    so ? el("label", {}, caixaSo, so) : null), resultado, lista);
  const linhas = itens.map(i => {
    const texto = el("p", {className: "resumo", textContent: i.texto ?? ""});
    texto.addEventListener("click", () => texto.classList.toggle("inteira"));
    const pegar = botao("Escolher", async () => {
      const erro = await escolher(i);
      if (!erro) return caixa.close();
      resultado.replaceChildren(aviso(erro, "erro"));
      caixa.scrollTop = 0;
    }, "", {ariaLabel: `Escolher ${i.nome}`});
    return {i, chave: chave(i.nome + " " + (i.detalhe ?? "")), el: el("div", {className: "opcao"}, el("div", {}, el("b", {textContent: i.nome}), chip(i.detalhe), i.nova ? chip("da mesa", "mesa") : null,
      fora && !i.sugerido ? chip(fora, "falta") : null, i.falta?.length ? chip("falta " + i.falta.join(", "), "falta") : null), pegar, i.texto ? texto : null)};
  });
  const filtrar = () => {
    const termo = chave(busca.value.trim());
    // Quem busca pelo nome vê tudo, mesmo o que não cabe.
    const achadas = linhas.filter(l => l.chave.includes(termo) && (!grupo.value || l.i.grupo === grupo.value) && (!so || !caixaSo.checked || (l.i.sugerido && !l.i.falta?.length)));
    lista.replaceChildren(...achadas.map(l => l.el));
    if (!achadas.length) lista.append(fraco(so && caixaSo.checked ? `Nada aqui. Desmarque "${so}" para ver o resto.` : "Nada com este nome."));
  };
  busca.addEventListener("input", filtrar);
  grupo.addEventListener("input", filtrar);
  caixaSo.addEventListener("input", filtrar);
  filtrar();
  busca.focus();
}
const verConta = (titulo, valor, conta, ...mais) => janela(titulo, el("p", {}, el("b", {className: "grande", textContent: valor})), fraco(conta || "Sem nada somado."), ...mais);

// Início e criação
function desenharInicio() {
  document.title = "Fichas de Ordem Paranormal";
  $("principal").replaceChildren(el("div", {className: "cabeca"}, el("h1", {textContent: "Personagens"}), botao("Criar personagem", () => { location.hash = "criar"; }, "principal")),
    personagens.length ? el("div", {className: "cartoes"}, ...personagens.map(p => el("a", {className: "cartao", href: `#p${p.id}`}, el("b", {textContent: p.nome}),
      el("span", {textContent: [p.classe + (p.trilha ? `, ${p.trilha}` : ""), p.origem].join(" · ")}),
      el("span", {className: "fraco", textContent: [p.classe === "Sobrevivente" ? `${p.estagio}º estágio` : p.nivel !== null ? `nível ${p.nivel}, NEX ${p.nex}%` : `NEX ${p.nex}%`, p.jogador].filter(Boolean).join(" · ")}))))
      : fraco("Nenhum personagem ainda. Ao criar, você diz a classe, a origem e os atributos. O resto a ficha vai pedindo."));
}

function desenharCriacao() {
  document.title = "Criar personagem";
  const grupo = new Grupo(cat.campos_de_criar), sobre = el("div", {className: "sobre"}), resultado = el("div");
  const mostrar = () => {
    const r = grupo.ler(), classe = cat.classes.find(c => String(c.id) === r.classe), origem = cat.origens.find(o => String(o.id) === r.origem);
    const soma = Object.keys(cat.atributos).reduce((a, x) => a + (parseInt(r[x]) || 0), 0), sobram = classe ? 5 + classe.pontos_de_atributo - soma : null;
    sobre.replaceChildren(...[
      classe && el("h3", {textContent: classe.nome}), classe && el("p", {textContent: classe.descricao}),
      classe && aviso(sobram > 0 ? `Atributos: ${sobram === 1 ? "falta 1 ponto" : `faltam ${sobram} pontos`}.` : sobram < 0 ? `Atributos: ${-sobram} a mais que a classe dá.` : "Atributos: pontos certos.", sobram ? "" : "bom"),
      classe && fraco("Todos começam em 1. Dá para baixar um para 0 e ganhar 1 ponto. Pela regra, nenhum começa acima de 3."),
      origem && el("h3", {textContent: origem.nome}), origem && el("p", {textContent: origem.descricao}),
      origem && el("p", {textContent: `Perícias: ${[...origem.pericias, origem.pericias_a_escolher ? `${origem.pericias_a_escolher} ${origem.regra_da_escolha}` : null].filter(Boolean).join(", ")}.`}),
      origem && el("p", {}, el("b", {textContent: origem.poder + ". "}), origem.do_poder)].filter(Boolean));
  };
  grupo.el.addEventListener("input", mostrar);
  mostrar();
  $("principal").replaceChildren(el("div", {className: "cabeca"}, el("h1", {textContent: "Criar personagem"})), el("div", {className: "criacao"}, el("div", {}, grupo.el, resultado,
    el("div", {className: "acoes"}, botao("Criar", async () => {
      const r = await pedir("ficha/criar", {dados: grupo.ler()});
      if (r.erro) return resultado.replaceChildren(aviso(maiuscula(r.erro), "erro"));
      personagens = r.personagens;
      location.hash = `p${r.id}`;
    }, "principal"), botao("Cancelar", () => { location.hash = ""; }, "leve"))), sobre));
}

// Escolhas que a ficha pede
// Com a regra de nível, o que vem da classe conta pelo nível.
const momento = nex => ficha.com_nivel ? `nível ${nex === 99 ? 20 : nex / 5}` : `NEX ${nex}%`;
const pericia = id => ficha.pericias.find(p => p.id === id);
function escolherPericia(titulo, ajuda, escolher, {so = null, sugerir = null, rotulo = null} = {}) {
  escolherUm({titulo, ajuda, so: rotulo, escolher: i => escolher(i.id), itens: ficha.pericias.filter(p => !so || so.includes(p.id)).map(p => ({
    id: p.id, nome: p.nome, detalhe: p.grau, texto: "", sugerido: sugerir ? sugerir(p) : true, nova: daMesa(p.id)}))});
}
async function escolherPoder(titulo, ajuda, pedido) {
  const r = await pedir("ficha/poderes", {id: ficha.id, dados: pedido});
  if (r.erro) return dizer(r.erro, "erro");
  const livre = pedido.como === "mestre";
  escolherUm({titulo, ajuda, so: livre ? null : "Só o que as regras deixam agora", fora: livre ? null : "não é desta escolha", itens: r.poderes.map(p => ({...p, nova: daMesa(p.id), falta: livre ? [] : p.falta,
    detalhe: p.segunda ? "de novo, pela afinidade" : p.grupo, texto: p.segunda ? p.afinidade : p.descricao})),
    escolher: p => fazer("dar_poder", {poder_id: p.id, segunda: p.segunda, ...pedido})});
}
const textoDoRitual = r => r.descricao + r.formas.map(f => `\n${maiuscula(f.forma)} (${f.resumo}): ${f.descricao}`).join("");
function escolherRitual(titulo, ajuda, escolher, {circulo = 4, rotulo = null, conhecidos = null} = {}) {
  escolherUm({titulo, ajuda, so: rotulo, itens: cat.rituais.filter(r => !conhecidos || conhecidos.has(r.id)).map(r => ({...r, detalhe: `${r.elemento} ${r.circulo}`, grupo: r.elemento,
    texto: textoDoRitual(r), nova: daMesa(r.id), sugerido: r.circulo <= circulo})), escolher});
}
function aprender(titulo, ajuda, dados, filtro) {
  escolherRitual(titulo, ajuda, r => {
    if (r.elemento !== "à escolha") return fazer("aprender", {ritual_id: r.id, ...dados});
    perguntar({titulo: r.nome, campos: [{nome: "elemento", rotulo: "Elemento", tipo: "lista", opcoes: cat.elementos}], botao: "Aprender",
      enviar: x => fazer("aprender", {ritual_id: r.id, elemento: x.elemento, ...dados})});
    return null;
  }, filtro);
}
function responderPoder(linha, {escolha, regra}, nome) {
  const responder = valor => fazer("escolher", {linha, escolha, valor}), titulo = nome ? `${nome}: ${escolha}` : `Escolher ${escolha}`, ajuda = regra ? maiuscula(regra) + "." : null;
  if (escolha.startsWith("perícia")) return escolherPericia(titulo, ajuda, responder);
  if (escolha === "ritual") {
    const conhecidos = regra?.includes("conhece") ? new Set(ficha.rituais.conhecidos.map(r => r.ritual_id)) : null;
    return escolherRitual(titulo, ajuda, r => responder(r.id), {conhecidos, ...(regra?.includes("1º círculo") ? {circulo: 1, rotulo: "Só de 1º círculo"} : {})});
  }
  if (escolha === "arma" || escolha === "item") {
    const tidos = ficha.itens.lista.filter(i => (i.tipo === "arma") === (escolha === "arma")), nomes = new Set(tidos.map(i => i.nome));
    return escolherUm({titulo, ajuda, so: "Só o que ele tem", escolher: i => responder(i.nome), itens: [
      ...tidos.map(i => ({nome: i.nome, detalhe: i.tipo, grupo: i.tipo, texto: i.descricao, sugerido: true})),
      ...cat.itens.filter(i => (i.tipo === "arma") === (escolha === "arma") && !nomes.has(i.nome)).map(i => ({nome: i.nome, detalhe: i.tipo, grupo: i.tipo, texto: i.descricao, nova: daMesa(i.id)}))]});
  }
  const campo = escolha === "atributo" ? {tipo: "lista", opcoes: Object.entries(cat.atributos)} : escolha === "elemento" ? {tipo: "lista", opcoes: cat.elementos} : {tipo: "texto"};
  perguntar({titulo: nome ?? "Escolher", ajuda, campos: [{nome: "valor", rotulo: maiuscula(escolha === "outra" ? "resposta" : escolha), ...campo}],
    enviar: r => r.valor.trim() ? responder(r.valor.trim()) : "Falta escolher."});
}
const TREINOS = {
  "classe": ["Perícia da classe", p => p.grau === "destreinado"], "origem": ["Perícia da origem", p => p.grau === "destreinado"],
  "aumento de Intelecto": ["Perícia pelo aumento de Intelecto", p => p.grau === "destreinado"],
  "grau de treinamento": ["Subir um grau de treinamento", p => p.grau !== "destreinado" && p.grau !== "expert"]};

// Abre a janela que resolve um aviso. Enquanto sobrar escolha do mesmo tipo, abre a próxima.
function resolver({texto, fazer: f}) {
  const ajuda = maiuscula(texto) + ".";
  const seguir = pedir => async dados => {
    const erro = await pedir(dados);
    if (!erro) {
      const proximo = ficha.avisos.find(a => a.fazer && a.fazer.abrir === f.abrir && a.fazer.motivo === f.motivo && a.fazer.pelo_poder === f.pelo_poder && !a.fazer.so === !f.so);
      if (proximo && ["treino", "ritual"].includes(f.abrir)) setTimeout(() => resolver(proximo));
    }
    return erro;
  };
  if (f.abrir === "editar") return editar();
  if (f.abrir === "trilha") return escolherTrilha();
  if (f.abrir === "elemento") return perguntar({titulo: "Elemento de afinidade", ajuda, campos: [{nome: "elemento", rotulo: "Elemento", tipo: "lista", opcoes: cat.elementos}],
    enviar: r => r.elemento ? fazer("elemento", r) : "Falta escolher."});
  if (f.abrir === "poder") return escolherPoder(f.vem_de ? "Escolher o poder que ele dá" : `Poder de classe${f.no_nex ? `, ${momento(f.no_nex)}` : ""}`, ajuda, f.vem_de ? {como: "outro poder", vem_de: f.vem_de} : {como: f.como, no_nex: f.no_nex});
  if (f.abrir === "treino") {
    const [titulo, sugerir] = TREINOS[f.motivo];
    return escolherPericia(f.no_nex ? `${titulo}, ${momento(f.no_nex)}` : titulo, f.regra ? `${ajuda} A origem diz: ${f.regra}.` : ajuda,
      seguir(id => fazer("treinar", {pericia_id: id, motivo: f.motivo, no_nex: f.no_nex})), {so: f.so, sugerir, rotulo: f.motivo === "grau de treinamento" ? "Só as que podem subir" : "Só as que ele ainda não treinou"});
  }
  if (f.abrir === "profissao") return mudarProfissao();
  if (f.abrir === "escolha") return responderPoder(f.linha, f, ficha.poderes.find(p => p.linha === f.linha)?.nome);
  if (f.abrir === "item") return editarItem(ficha.itens.lista.find(i => i.linha === f.linha));
  if (f.abrir === "ritual") {
    const filtro = {circulo: f.circulo, rotulo: `Só até o ${f.circulo}º círculo`};
    return escolherRitual(f.no_nex ? `Escolher ritual, ${momento(f.no_nex)}` : "Escolher ritual", ajuda, async r => {
      if (r.elemento !== "à escolha") return seguir(d => fazer("aprender", d))({ritual_id: r.id, pelo_poder: f.pelo_poder, no_nex: f.no_nex});
      perguntar({titulo: r.nome, campos: [{nome: "elemento", rotulo: "Elemento", tipo: "lista", opcoes: cat.elementos}], botao: "Aprender",
        enviar: seguir(x => fazer("aprender", {ritual_id: r.id, elemento: x.elemento, pelo_poder: f.pelo_poder, no_nex: f.no_nex}))});
      return null;
    }, filtro);
  }
}
function escolherTrilha() {
  escolherUm({titulo: "Escolher trilha", escolher: t => fazer("trilha", {trilha_id: t.id}), itens: cat.trilhas.filter(t => t.classe_id === null || t.classe_id === ficha.classe_id).map(t => ({
    id: t.id, nome: t.nome, texto: [t.descricao, t.regra_especial, ...t.poderes].filter(Boolean).join("\n"), nova: daMesa(t.id)}))});
}
const virarAgente = () => perguntar({titulo: "Virar agente", ajuda: "O treinamento especial da Ordem. Ele guarda tudo o que tem de Sobrevivente, soma o que a classe dá na troca e não sobe mais de estágio. Não tem volta.",
  campos: ficha.virar_agente, botao: "Virar agente", enviar: r => fazer("virar_agente", r)});
const mudarProfissao = () => perguntar({titulo: "Profissão", campos: [{nome: "profissao", rotulo: "Qual profissão", tipo: "texto"}], valores: {profissao: ficha.pericias.find(p => p.nome === "Profissão").profissao ?? ""},
  enviar: r => r.profissao.trim() ? fazer("pericia", {pericia_id: ficha.pericias.find(p => p.nome === "Profissão").id, profissao: r.profissao.trim()}) : "Falta escrever a profissão."});
function editar() {
  const apagar = comCerteza("Apagar personagem", async () => {
    const r = await pedir("ficha/apagar", {id: ficha.id});
    if (r.erro) return dizer(r.erro, "erro");
    personagens = r.personagens;
    caixa.close();
    location.hash = "";
  });
  const caixa = perguntar({titulo: "Editar personagem", campos: ficha.editar.campos, valores: ficha.editar.respostas, enviar: respostas => fazer("editar", {respostas}), extra: apagar});
}

// Ajustes do mestre
const FAZ_DO_AJUSTE = {somar: "Somar ou tirar", definir: "Trocar por um valor fixo", dados_no_teste: "Dar d20 a mais (ou a menos)"};
function novoAjuste(valores = {}) {
  const que = faz => cat.alvos.filter(a => a.faz.includes(faz)).map(a => a.codigo), comDado = que("dados_no_teste"), semDado = que("somar").filter(c => !comDado.includes(c));
  const opcoes = lista => lista.map(x => [x, FAZ_DO_AJUSTE[x]]);
  perguntar({titulo: "Novo ajuste", ajuda: "Buff, penalidade ou regra da mesa. Dá para desligar e ligar depois.", botao: "Criar", valores, campos: [
    {nome: "motivo", rotulo: "Motivo", tipo: "texto", ajuda: "Aparece na conta, como \"Pacto com a entidade\"."},
    {nome: "alvo", rotulo: "O que muda", tipo: "lista", opcoes: cat.alvos.map(a => [a.codigo, a.nome, a.grupo])},
    {nome: "simples", rotulo: "Como", tipo: "lista", padrao: "somar", opcoes: opcoes(["somar", "definir"]), se: {alvo: semDado}},
    {nome: "com_dado", rotulo: "Como", tipo: "lista", padrao: "somar", opcoes: opcoes(["somar", "definir", "dados_no_teste"]), se: {alvo: comDado}},
    {nome: "valor", rotulo: "Valor", tipo: "numero", ajuda: "Use –5 para tirar.", se: {alvo: [...comDado, ...semDado]}},
    {nome: "a_cada", rotulo: "Repetir", tipo: "lista", opcoes: [["", "não, é uma vez só"], ["5% de NEX", "a cada 5% de NEX"], ["10% de NEX", "a cada 10% de NEX"], ["NEX ímpar", "a cada NEX ímpar"]], se: {alvo: [...comDado, ...semDado]}},
    {nome: "item", rotulo: "Só em um item", tipo: "lista", opcoes: [["", "não, é do personagem"], ...ficha.itens.lista.map(i => [String(i.linha), i.nome])]}],
    enviar: r => r.alvo ? fazer("ajustar", {motivo: r.motivo, alvo: r.alvo, operacao: r.simples ?? r.com_dado ?? "conceder", valor: r.valor, a_cada: r.a_cada, item: r.item ? Number(r.item) : null}) : "Falta dizer o que muda."});
}

// A ficha
function desenharFicha() {
  const altura = scrollY, foco = document.activeElement?.getAttribute("aria-label");
  document.title = ficha.nome;
  $("principal").replaceChildren(cabeca(), ...pendencias(), recursos(), el("div", {className: "colunas"}, el("div", {}, atributos(), valores(), pericias(), outros()),
    el("div", {}, abas(), el("div", {role: "tabpanel", ariaLabel: aba}, ...ABAS[aba]()))));
  scrollTo(0, altura);
  if (foco && !document.querySelector("dialog[open]")) [...document.querySelectorAll("[aria-label]")].find(e => e.ariaLabel === foco)?.focus({preventScroll: true});
}
const cabeca = () => el("div", {className: "cabeca"}, el("div", {}, el("h1", {textContent: ficha.nome}),
  el("p", {className: "fraco", textContent: [ficha.classe + (ficha.trilha ? `, ${ficha.trilha}` : ""), ficha.origem, ficha.progresso, ficha.jogador].filter(Boolean).join(" · ")})),
  el("div", {className: "botoes"}, ficha.proximo ? botao(`Subir para ${ficha.proximo}`, () => agir("subir")) : null, ficha.virar_agente ? botao("Virar agente", virarAgente) : null, botao("Editar", editar), botao("Encher tudo", () => agir("encher"))));

function pendencias() {
  const faltam = ficha.avisos.filter(a => a.fazer), regras = ficha.avisos.filter(a => !a.fazer), saida = [];
  if (faltam.length) saida.push(el("section", {className: "faltam"}, el("h2", {textContent: `Falta escolher (${faltam.length})`}), ...faltam.map(a =>
    el("div", {}, el("span", {textContent: maiuscula(a.texto)}), botao("Escolher", () => resolver(a), "", {ariaLabel: `Escolher: ${a.texto}`})))));
  if (regras.length) saida.push(el("section", {className: "regras"}, dobra("regras", [el("b", {textContent: `Fora das regras (${regras.length})`}), el("span", {className: "fraco", textContent: " nada é bloqueado, o mestre decide"})],
    el("ul", {}, ...regras.map(a => el("li", {textContent: maiuscula(a.texto)}))))));
  return saida;
}

function recursos() {
  return el("section", {className: "recursos"}, ...ficha.recursos.map(r => {
    const quanto = el("input", {type: "text", inputMode: "numeric", placeholder: "1", ariaLabel: `Quanto de ${r.nome}`});
    const mudar = lado => {
      const n = quanto.value.trim() === "" ? 1 : Number(quanto.value);
      Number.isInteger(n) && n >= 0 ? agir("atual", {recurso: r.codigo, quanto: lado * n}) : dizer("Escreva um número inteiro, sem sinal.", "erro");
    };
    return el("div", {className: "recurso " + r.codigo}, el("div", {className: "linha-do-recurso"},
      botao(r.nome, () => verConta(`${r.nome}, no máximo`, r.maximo, r.conta, el("div", {className: "acoes"}, botao("Mudar o máximo", () => novoAjuste({alvo: r.codigo === "pv" ? "pv_max" : r.codigo === "san" ? "san_max" : "pe_max"})))), "leve"),
      el("strong", {textContent: `${r.atual}/${r.maximo}`}), r.codigo === "pv" && ficha.machucado ? chip(r.atual ? "machucado" : "0 PV", "falta") : null),
      el("div", {className: "barra"}, el("div", {style: `width:${r.maximo ? Math.min(100, r.atual / r.maximo * 100) : 0}%`})),
      el("div", {className: "botoes"}, botao("Perder", () => mudar(-1), "", {ariaLabel: `Perder ${r.nome}`}), quanto, botao("Ganhar", () => mudar(1), "", {ariaLabel: `Ganhar ${r.nome}`})));
  }));
}
const atributos = () => el("section", {className: "atributos"}, ...ficha.atributos.map(a => botao("", () => verConta(a.nome, a.texto, a.conta, el("div", {className: "acoes"},
  botao(`Rolar ${textoDoTeste(a.valor, 0)}`, () => rolarTeste(`Teste de ${a.nome}`, a.valor, 0), "principal"), botao("Ajustar", () => novoAjuste({alvo: `atributo_${a.codigo.toLowerCase()}`})))), "", {ariaLabel: `${a.nome} ${a.texto}`}))
  .map((b, i) => { b.append(el("strong", {textContent: ficha.atributos[i].texto}), el("span", {textContent: ficha.atributos[i].codigo})); return b; }));
const UNIDADE = {deslocamento: " m", carga: " espaços"};
function valores() {
  const linha = v => {
    const b = botao("", () => verConta(v.nome, v.texto, v.conta, v.codigo ? el("div", {className: "acoes"}, botao("Ajustar", () => novoAjuste({alvo: v.codigo}))) : null), "valor", {ariaLabel: `${v.nome} ${v.texto}`});
    b.append(el("span", {textContent: v.nome}), el("b", {textContent: v.texto + (UNIDADE[v.codigo] ?? "")}));
    return b;
  };
  return el("section", {className: "painel"}, ...[...ficha.valores, ...ficha.outros].map(linha));
}
function pericias() {
  const linha = p => el("div", {className: "pericia" + (p.falta_treino ? " apagada" : "")},
    botao("", () => rolarTeste(p.nome, p.dados, p.bonus, [p.falta_kit ? "sem o kit, leva –5" : "", p.falta_treino ? "esta perícia exige treino" : ""].filter(Boolean).join(", ")), "rolar", {ariaLabel: `Rolar ${p.nome}`}),
    botao("Ver", () => verPericia(p), "leve", {ariaLabel: `Ver ${p.nome}`}));
  return el("section", {className: "painel"}, el("h2", {textContent: "Perícias"}), ...ficha.pericias.map(p => {
    const l = linha(p);
    l.firstChild.append(el("span", {}, p.nome + (p.profissao ? ` (${p.profissao})` : ""), p.grau === "destreinado" ? null : chip(p.grau, "grau"), p.falta_kit ? chip("sem kit") : null), el("b", {textContent: textoDoTeste(p.dados, p.bonus)}));
    return l;
  }), el("div", {className: "varios momentos"}, ...Object.entries(cat.momentos).map(([codigo, nome]) => {
    const caixa = el("input", {type: "checkbox", checked: momentos.has(codigo), ariaLabel: nome});
    caixa.addEventListener("change", async () => { caixa.checked ? momentos.add(codigo) : momentos.delete(codigo); await carregar(ficha.id); });
    return el("label", {}, caixa, nome);
  })));
}
function verPericia(p) {
  const codigo = cat.alvos.find(a => a.nome === p.nome && a.grupo === "Perícias e testes")?.codigo;
  const atributo = el("select", {ariaLabel: "Atributo de rolagem"}, ...Object.entries(cat.atributos).map(([v, t]) => new Option(t, v, false, v === p.atributo)));
  const caixa = janela(p.nome, el("p", {}, el("b", {className: "grande", textContent: textoDoTeste(p.dados, p.bonus)})),
    fraco(`Dados: ${p.conta_dos_dados || "nenhum"}. Bônus: ${p.conta_do_bonus || "nenhum"}.` + (p.pode_usar.length ? ` Pode usar ${p.pode_usar.join(" ou ")}.` : "")),
    el("label", {}, "Atributo de rolagem", atributo), el("h3", {textContent: `Treino: ${p.grau}`}),
    ...p.treinos.map(t => el("div", {className: "entre"}, el("span", {textContent: maiuscula(t.texto)}), botao("Tirar", mudar(() => agir("tirar_treino", {id: t.id})), "leve"))),
    el("div", {className: "acoes"}, botao("Mestre dá um grau", mudar(() => agir("treinar", {pericia_id: p.id, motivo: "mestre"}))),
      codigo ? botao("Ajustar", mudar(() => novoAjuste({alvo: codigo}))) : null, p.nome === "Profissão" ? botao("Qual profissão", mudar(mudarProfissao)) : null));
  atributo.addEventListener("change", mudar(() => agir("pericia", {pericia_id: p.id, atributo: atributo.value})));
  function mudar(acao) { return () => { caixa.close(); acao(); }; }
}
const outros = () => el("section", {className: "painel"}, dobra("proficiencias", [el("b", {textContent: "Proficiências"})], el("p", {textContent: maiuscula(ficha.proficiencias.join(", ")) || "Nenhuma."})),
  ficha.lembretes.length ? dobra("lembretes", [el("b", {textContent: `Só em certas situações (${ficha.lembretes.length})`})], el("ul", {}, ...ficha.lembretes.map(l => el("li", {textContent: l})))) : null);

const abas = () => el("div", {className: "abas", role: "tablist"}, ...Object.keys(ABAS).map(nome => {
  const b = botao(nome, () => { aba = nome; desenharFicha(); }, "", {role: "tab", ariaSelected: String(nome === aba)});
  return b;
}));

// Ataques
function cartaoDeAtaque(base) {
  const nome = `${ficha.id}|${base.item}`, estado = marcados.get(nome) ?? {modo: null, marcas: {}}, caixa = el("section", {className: "cartao-de-jogo"});
  let vez = 0;
  const refazer = async () => {
    marcados.set(nome, estado);
    const esta = ++vez, r = await pedir("ficha/atacar", {id: ficha.id, dados: {item: base.item, modo: estado.modo, marcas: estado.marcas}, condicoes: [...momentos]});
    if (esta !== vez) return;
    if (r.erro) { estado.marcas = {}; estado.modo = null; dizer(r.erro, "erro"); return desenhar(base); }
    desenhar(r.ataque);
  };
  const opcao = o => {
    const marcada = o.nome in estado.marcas, resposta = estado.marcas[o.nome];
    const marca = el("input", {type: "checkbox", checked: marcada, ariaLabel: `${o.nome} em ${base.nome}`});
    marca.addEventListener("change", () => {
      if (marca.checked) estado.marcas[o.nome] = o.pede === "dividir" ? o.ate : o.pede === "vezes" ? 1 : o.pede === "sorteio" ? dado(Number(o.sorteio.split("d")[1]) || 6) : null;
      else delete estado.marcas[o.nome];
      refazer();
    });
    let quanto = null;
    if (marcada && o.pede === "dividir") {
      quanto = el("select", {ariaLabel: `Quanto de ${o.nome} vai para o ataque`}, ...Array.from({length: o.ate / 5 + 1}, (_, n) => new Option(`+${o.ate - n * 5} no ataque, +${n * 5} no dano`, o.ate - n * 5, false, o.ate - n * 5 === resposta)));
    } else if (marcada && o.pede) quanto = el("input", {type: "text", inputMode: "numeric", value: resposta, ariaLabel: o.pede === "vezes" ? `Quantas vezes ${o.nome}` : `Quanto saiu em ${o.nome}`});
    quanto?.addEventListener("change", () => { estado.marcas[o.nome] = Number(quanto.value); refazer(); });
    return el("div", {className: "marca"}, el("label", {}, marca, o.texto), quanto);
  };
  const desenhar = a => {
    const muda = a.opcoes.filter(o => o.muda), resto = a.opcoes.filter(o => !o.muda), modo = el("select", {ariaLabel: `Como atacar com ${base.nome}`}, new Option("ataque normal", ""), ...base.modos.map(m => new Option(m, m, false, m === estado.modo)));
    modo.addEventListener("change", () => { estado.modo = modo.value || null; refazer(); });
    const dano = critico => () => rolarPartes(`${a.nome}: dano${critico ? " crítico" : ""}`, critico ? a.critico : a.dano);
    const rolar = () => rolarTeste(a.nome, a.dados, a.bonus, "", natural => {
      const saiu = a.dano.length && natural >= a.margem;
      return [saiu ? chip("crítico", "falta") : null, a.dano.length ? botao("Dano", dano(false), saiu ? "" : "principal") : null, a.dano.length ? botao(`Crítico x${a.multiplicador}`, dano(true), saiu ? "principal" : "") : null];
    });
    caixa.replaceChildren(...[el("div", {className: "entre"}, el("h3", {}, base.nome, " ", a.em_uso ? null : chip("guardada")), base.modos.length ? modo : null), el("p", {textContent: a.resumo}),
      el("div", {className: "botoes"}, botao("Atacar", rolar, "principal", {ariaLabel: `Atacar com ${base.nome}`}), a.custo ? botao(`Gastar ${a.custo} ${ficha.sem_sanidade ? "PD" : "PE"}`, () => agir("gastar", {pe: a.custo, motivo: a.nome})) : null),
      ...a.avisos.filter(x => x !== "a arma não está em uso").map(x => aviso(maiuscula(x), "")), ...a.textos.map(t => fraco(t)),
      muda.length ? dobra(`marcas ${nome}`, [el("span", {textContent: `Usar neste ataque (${muda.length})`}), ...Object.keys(estado.marcas).map(m => chip(m, "grau"))], ...muda.map(opcao)) : null,
      resto.length ? dobra(`resto ${nome}`, [el("span", {textContent: `Outros usos, que não mudam os números (${resto.length})`})], ...resto.map(opcao)) : null,
      dobra(`conta ${nome}`, [el("span", {textContent: "De onde vêm os números"})], fraco(`Dados: ${a.conta_dos_dados || "nenhum"}`), fraco(`Bônus: ${a.conta_do_teste || "nenhum"}`), fraco(`Bônus no dano: ${a.conta_do_dano || "nenhum"}`))].filter(Boolean));
  };
  desenhar(base);
  if (estado.modo || Object.keys(estado.marcas).length) refazer();
  return caixa;
}

// Poderes
function usar(poder, uso) {
  const custo = {pe: uso.pe, pv: uso.pv, san: uso.san, motivo: poder.nome};
  if (!uso.varia && !uso.mais) return agir("gastar", custo);
  perguntar({titulo: poder.nome, ajuda: uso.texto, botao: "Gastar", campos: [{nome: "n", rotulo: uso.varia ? "Quantos PE" : `Quantas vezes a mais (${uso.mais} PE por ${uso.por})`, tipo: "passo", minimo: 0, maximo: 99, padrao: "0"}],
    enviar: r => fazer("gastar", {...custo, pe: uso.varia ? r.n : uso.pe + uso.mais * (parseInt(r.n) || 0)})});
}
const textoDoCusto = u => [u.varia ? "PE" : u.pe || u.mais ? `${u.pe}${u.mais ? "+" : ""} ${ficha.sem_sanidade ? "PD" : "PE"}` : "", u.pv ? `${u.pv} PV` : "", u.san ? `${u.san} de Sanidade` : ""].filter(Boolean).join(" e ");
function cartaoDePoder(p) {
  const nome = `poder ${p.linha ?? p.nome}`;
  return el("section", {className: "cartao-de-jogo"}, dobra(nome, [el("b", {textContent: p.nome + (p.segunda ? ", com afinidade" : "")}), chip(p.de_onde), chip(p.elemento, "elemento"), daMesa(p.poder_id) ? chip("da mesa", "mesa") : null, ...p.escolhas.filter(e => e.texto).map(e => chip(e.texto, "grau"))],
    el("p", {className: "texto", textContent: p.descricao}),
    ...p.escolhas.map(e => el("div", {className: "entre"}, el("span", {textContent: `${maiuscula(e.escolha)}: ${e.texto ?? "falta escolher"}${e.regra ? ` (${e.regra})` : ""}`}), botao(e.texto ? "Trocar" : "Escolher", () => responderPoder(p.linha, e, p.nome), "leve"))),
    p.pode_tirar ? comCerteza("Tirar poder", () => agir("tirar_poder", {linha: p.linha})) : null),
    ...p.usos.map(u => el("div", {className: "entre"}, el("span", {className: "fraco", textContent: u.texto.replace(/^ativar: /, "")}), textoDoCusto(u) ? botao(`Gastar ${textoDoCusto(u)}`, () => usar(p, u), "", {ariaLabel: `Gastar em ${p.nome}, ${u.nome}`}) : null)));
}

// Rituais
function porEmMim({ritual, forma, custo, conhecido}) {
  const itens = ficha.itens.lista.map(i => [String(i.linha), i.nome]), mods = cat.modificacoes.filter(m => m.especie === "modificação"), se = conhecido ? {fica_valendo: [true]} : {};
  const campos = conhecido ? [{nome: "fica_valendo", rotulo: `Pôr o efeito em ${ficha.nome}`, tipo: "marcar", inteiro: true, padrao: forma.pede_item || forma.resumo.includes("você")}] : [];
  if (forma.opcoes.length) campos.push({nome: "opcao", rotulo: "Opção", tipo: "lista", padrao: forma.opcoes.length === 1 ? forma.opcoes[0] : "", opcoes: forma.opcoes, se});
  if (forma.pede_item) campos.push({nome: "item", rotulo: "Em qual item", tipo: "lista", opcoes: itens, se});
  if (ritual.elemento === "à escolha") campos.push({nome: "elemento", rotulo: "Elemento", tipo: "lista", padrao: conhecido?.elemento ?? "", opcoes: cat.elementos, se});
  for (let n = 1; n <= forma.modificacoes; n++) campos.push({nome: `m${n}`, rotulo: `Modificação ${n}`, tipo: "lista", opcoes: mods.map(m => [String(m.id), m.nome]), se},
    {nome: `p${n}`, rotulo: "Em qual perícia", tipo: "lista", opcoes: cat.pericias.map(p => [String(p.id), p.nome]), se: {...se, [`m${n}`]: mods.filter(m => m.escolhe === "perícia").map(m => String(m.id))}});
  perguntar({titulo: `${ritual.nome}, forma ${forma.forma}`, ajuda: forma.resumo, botao: conhecido ? `Conjurar por ${custo} ${ficha.sem_sanidade ? "PD" : "PE"}` : "Pôr o efeito", campos, enviar: r => {
    const valendo = conhecido ? r.fica_valendo : true;
    if (valendo && forma.pede_item && !r.item) return "Falta dizer em qual item.";
    return fazer("conjurar", {ritual_id: ritual.id, nome: ritual.nome, forma: forma.forma, paga: Boolean(conhecido), elemento_dele: conhecido?.elemento, fica_valendo: valendo, opcao: r.opcao, item: r.item ? Number(r.item) : null, elemento: r.elemento,
      modificacoes: Array.from({length: forma.modificacoes}, (_, n) => ({id: Number(r[`m${n + 1}`]), escolha: r[`p${n + 1}`] ? Number(r[`p${n + 1}`]) : null})).filter(m => m.id)});
  }});
}
function receberEfeito() {
  const itens = cat.rituais.flatMap(r => r.formas.filter(f => f.fica_valendo).map(f => ({ritual: r, forma: f, nome: `${r.nome}, ${f.forma}`, detalhe: `${r.elemento} ${r.circulo}`, grupo: r.elemento, texto: f.descricao, nova: daMesa(r.id)})));
  escolherUm({titulo: "Receber o efeito de um ritual", ajuda: "Para quando outra pessoa conjura em você. Não gasta nada. Só aparecem os que mudam números da ficha.", itens, escolher: i => {
    if (!i.forma.opcoes.length && !i.forma.pede_item && i.ritual.elemento !== "à escolha") return fazer("conjurar", {ritual_id: i.ritual.id, forma: i.forma.forma, fica_valendo: true});
    porEmMim(i);
    return null;
  }});
}
function cartaoDeRitual(r) {
  const doCatalogo = cat.rituais.find(x => x.id === r.ritual_id);
  const conjurar = f => {
    const forma = doCatalogo.formas.find(x => x.forma === f.forma);
    forma.fica_valendo ? porEmMim({ritual: doCatalogo, forma, custo: f.custo.texto, conhecido: r}) : agir("conjurar", {ritual_id: r.ritual_id, nome: r.nome, forma: f.forma, paga: true, elemento_dele: r.elemento});
  };
  return el("section", {className: "cartao-de-jogo"}, dobra(`ritual ${r.ritual_id} ${r.elemento}`, [el("b", {textContent: r.nome}), chip(`${r.elemento ?? "elemento a escolher"} ${r.circulo}`, "elemento"), chip(r.de_onde), r.so_em_voce ? chip("só em você") : null, daMesa(r.ritual_id) ? chip("da mesa", "mesa") : null],
    el("p", {textContent: r.descricao}), ...r.formas.map(f => el("p", {className: "texto"}, el("b", {textContent: maiuscula(f.forma) + ". "}), maiuscula(f.resumo) + (f.resistencia ? `, resistência ${f.resistencia}` : "") + ".\n" + f.descricao)),
    r.linhas.length ? comCerteza("Esquecer ritual", () => agir("esquecer", {linha: r.linhas[0]})) : null),
    ...r.formas.map(f => el("div", {className: "entre" + (f.falta.length ? " apagada" : "")}, el("span", {}, `${maiuscula(f.forma)}, DT ${f.dt.texto}`, f.falta.length ? chip("falta " + f.falta.join(", "), "falta") : null),
      el("div", {className: "botoes"}, ...f.rolagens.map(d => botao(d.texto, () => rolarPartes(`${r.nome}, ${f.forma}`, [d]), "leve", {ariaLabel: `Rolar ${r.nome}: ${d.texto}`})), botao(`Conjurar, ${f.custo.texto} ${ficha.sem_sanidade ? "PD" : "PE"}`, () => conjurar(f), "", {ariaLabel: `Conjurar ${r.nome}, ${f.forma}`})))));
}

// Itens
const NUMERICAS = ["perícia", "ritual", "poder"];
async function campoDaEscolha(escolhe) {
  if (!escolhe) return [];
  const nomes = lista => lista.map(x => [String(x.id), x.nome]);
  let campo = {tipo: "texto"};
  if (escolhe === "elemento") campo = {tipo: "lista", opcoes: cat.elementos};
  if (escolhe === "perícia") campo = {tipo: "lista", opcoes: nomes(cat.pericias)};
  if (escolhe === "ritual") campo = {tipo: "lista", opcoes: nomes(cat.rituais)};
  if (escolhe === "poder") campo = {tipo: "lista", opcoes: nomes((await pedir("ficha/poderes", {id: ficha.id, dados: {como: "mestre"}})).poderes.filter(p => p.tipo === "paranormal"))};
  return [{nome: "escolha", rotulo: maiuscula(escolhe), ...campo}];
}
const valorDaEscolha = (escolhe, valor) => valor && NUMERICAS.includes(escolhe) ? Number(valor) : valor;
const romano = n => n === null ? "conforme o ritual" : ["0", "I", "II", "III", "IV"][n];
function pegarItem() {
  escolherUm({titulo: "Pegar item", itens: cat.itens.map(i => ({...i, grupo: i.tipo, detalhe: `${i.tipo}, categoria ${romano(i.categoria)}, ${String(i.espacos).replace(".", ",")} esp.`, texto: i.descricao, nova: daMesa(i.id)})), escolher: async i => {
    const campos = [{nome: "quantidade", rotulo: "Quantidade", tipo: "passo", minimo: 1, maximo: 999, padrao: "1"}, ...await campoDaEscolha(i.escolhe),
      {nome: "em_uso", rotulo: "Já em uso", tipo: "marcar", padrao: ["arma", "proteção"].includes(i.tipo)}, {nome: "fora", rotulo: "Não conta no limite da patente (achado ou dado pelo mestre)", tipo: "marcar", inteiro: true}];
    perguntar({titulo: i.nome, campos, botao: "Pegar", enviar: r => fazer("pegar", {item_id: i.id, quantidade: r.quantidade, escolha: valorDaEscolha(i.escolhe, r.escolha), em_uso: r.em_uso, conta_no_limite: !r.fora})});
    return null;
  }});
}
async function editarItem(i) {
  const campos = [{nome: "apelido", rotulo: "Apelido", tipo: "texto"}, {nome: "quantidade", rotulo: "Quantidade", tipo: "passo", minimo: 1, maximo: 999}, ...await campoDaEscolha(i.escolhe),
    ...(i.cargas === null ? [] : [{nome: "cargas", rotulo: maiuscula(i.medida ?? "cargas"), tipo: "passo", minimo: 0, maximo: i.ate ?? 999}]), {nome: "fora", rotulo: "Não conta no limite da patente", tipo: "marcar", inteiro: true}];
  const escolhido = campos.find(c => c.nome === "escolha")?.opcoes?.find(o => o === i.escolhido || o[1] === i.escolhido);
  perguntar({titulo: i.nome, campos, valores: {apelido: i.apelido ?? "", quantidade: String(i.quantidade), cargas: String(i.cargas), fora: !i.conta_no_limite, escolha: Array.isArray(escolhido) ? escolhido[0] : i.escolhido ?? ""},
    enviar: r => fazer("item", {linha: i.linha, apelido: r.apelido, quantidade: parseInt(r.quantidade) || 1, conta_no_limite: !r.fora, escolha: valorDaEscolha(i.escolhe, r.escolha), ...(r.cargas === undefined ? {} : {cargas: parseInt(r.cargas) || 0})})});
}
async function modificar(i) {
  const r = await pedir("ficha/modificacoes", {dados: {linha: i.linha}});
  if (r.erro) return dizer(r.erro, "erro");
  escolherUm({titulo: `Modificar ${i.nome}`, so: "Só as que cabem neste item", fora: "não cabe", itens: cat.modificacoes.map(m => ({...m, grupo: m.especie, detalhe: [m.especie, m.elemento, m.cabe_em].filter(Boolean).join(", "), texto: m.descricao, sugerido: r.cabem.includes(m.id), nova: daMesa(m.id)})), escolher: async m => {
    if (!m.escolhe) return fazer("modificar", {linha: i.linha, modificacao_id: m.id});
    perguntar({titulo: m.nome, campos: await campoDaEscolha(m.escolhe), botao: "Pôr no item", enviar: x => x.escolha || m.escolha_opcional ? fazer("modificar", {linha: i.linha, modificacao_id: m.id, escolha: valorDaEscolha(m.escolhe, x.escolha)}) : "Falta escolher."});
    return null;
  }});
}
function cartaoDeItem(i) {
  const largar = i.quantidade > 1 ? botao("Largar", () => perguntar({titulo: `Largar ${i.nome}`, botao: "Largar", campos: [{nome: "n", rotulo: `Quantos, de ${i.quantidade}`, tipo: "passo", minimo: 1, maximo: i.quantidade, padrao: "1"}],
    enviar: r => fazer("largar", {linha: i.linha, quantidade: parseInt(r.n) || 1})}), "leve") : comCerteza("Largar", () => agir("largar", {linha: i.linha}));
  return el("section", {className: "cartao-de-jogo"}, dobra(`item ${i.linha}`, [el("b", {textContent: i.nome + (i.quantidade > 1 ? ` ×${i.quantidade}` : "")}), i.em_uso ? chip("em uso", "grau") : null, chip(`categoria ${i.categoria}`), chip(`${i.espacos} esp.`),
    chip(i.escolhido, "elemento"), i.conta_no_limite ? null : chip("fora da patente"), ...i.modificacoes.map(m => chip(m.nome + (m.escolhido ? `: ${m.escolhido}` : ""), "mesa"))],
    i.apelido ? fraco(i.nome_do_item) : null, el("p", {className: "texto", textContent: i.descricao}), i.habilidades.length ? el("ul", {}, ...i.habilidades.map(h => el("li", {textContent: h}))) : null,
    i.modificacoes.length ? fraco(`Categoria: ${i.conta_da_categoria}`) : null, ...i.modificacoes.map(m => el("div", {className: "entre"}, el("span", {}, el("b", {textContent: m.nome + ". "}), m.descricao), m.por ? chip(`por ${m.por}`) : botao("Tirar", () => agir("tirar_modificacao", {id: m.id}), "leve", {ariaLabel: `Tirar ${m.nome}`}))),
    el("div", {className: "botoes"}, botao("Modificar", () => modificar(i)), botao("Editar", () => editarItem(i)), botao("Ajustar", () => novoAjuste({item: String(i.linha)})), largar)),
    el("div", {className: "botoes"}, i.modo === "consumido" && i.tipo !== "munição" ? null : botao(i.em_uso ? "Guardar" : "Usar", () => agir("usar", {linha: i.linha, em_uso: !i.em_uso}), "", {ariaLabel: `${i.em_uso ? "Guardar" : "Usar"} ${i.nome}`}),
      i.cargas !== null || i.modo === "consumido" ? botao("Gastar 1", () => agir("gastar_item", {linha: i.linha}), "", {ariaLabel: `Gastar 1 de ${i.nome}`}) : null,
      i.cargas !== null ? el("span", {className: "fraco", textContent: `${i.cargas}${i.ate ? ` de ${i.ate}` : ""} ${i.medida ?? "cargas"}`}) : null, i.cargas !== null && i.ate && i.cargas < i.ate ? botao("Recarregar", () => agir("recarregar", {linha: i.linha}), "leve", {ariaLabel: `Recarregar ${i.nome}`}) : null));
}

const ABAS = {
  Ataques: () => ficha.ataques.map(cartaoDeAtaque),
  Poderes: () => [el("div", {className: "botoes"}, botao("Poder da classe", () => {
    const vaga = ficha.avisos.find(a => a.fazer?.abrir === "poder" && a.fazer.como === "escolha");
    vaga ? resolver(vaga) : escolherPoder("Poder de classe", "Não sobra vaga: o que entrar aqui vira aviso.", {como: "escolha"});
  }), botao("Dado pelo mestre", () => escolherPoder("Poder dado pelo mestre", "Aqui entra qualquer poder, sem conferir requisito.", {como: "mestre"})),
  ficha.com_nivel ? botao("Transcender pela exposição", () => escolherPoder("Transcender pela exposição", null, {como: "exposição"})) : null), ...ficha.poderes.map(cartaoDePoder)],
  Rituais: () => {
    const r = ficha.rituais;
    return [el("p", {textContent: `DT ${r.dt.texto} · até ${r.circulo}º círculo · até ${r.limite_pe} ${ficha.sem_sanidade ? "PD" : "PE"} por turno · ${r.no_limite} de ${r.limite} no limite de conhecidos`}),
      el("div", {className: "botoes"}, botao("Aprender ritual", () => aprender("Aprender ritual", "Fora das escolhas dos poderes: pelo mestre ou pela história.", {})), botao("Receber efeito de um ritual", receberEfeito)),
      ...(r.ativos.length ? [el("section", {className: "cartao-de-jogo"}, el("h3", {textContent: "Valendo agora"}), ...r.ativos.map(a => el("div", {className: "entre"}, el("span", {}, el("b", {textContent: `${a.nome}, ${a.forma}`}), a.detalhe ? ` (${a.detalhe})` : "", el("small", {textContent: ` ${a.duracao}`})),
        a.id ? botao("Encerrar", () => agir("encerrar", {id: a.id}), "", {ariaLabel: `Encerrar ${a.nome}`}) : null)))] : []), ...r.conhecidos.map(cartaoDeRitual)];
  },
  Itens: () => {
    const i = ficha.itens;
    return [el("p", {}, `${i.espacos} de ${i.carga} espaços`, i.sobrecarregado ? chip("sobrecarregado", "falta") : null, ` · ${i.patente}, crédito ${i.credito} · ${i.limites.join(", ")}`), ...i.precos.map(x => aviso(x, "")),
      el("div", {className: "botoes"}, botao("Pegar item", pegarItem)), ...i.lista.map(cartaoDeItem)];
  },
  Ajustes: () => [fraco("Buffs, penalidades e regras da mesa. Entram por cima da conta, e dá para ligar e desligar."), el("div", {className: "botoes"}, botao("Novo ajuste", () => novoAjuste())),
    ...ficha.ajustes.map(a => {
      const caixa = el("input", {type: "checkbox", checked: a.ligado, ariaLabel: `${a.motivo} ligado`});
      caixa.addEventListener("change", () => agir("ligar_ajuste", {id: a.id, ligado: caixa.checked}));
      return el("section", {className: "cartao-de-jogo entre" + (a.ligado ? "" : " apagada")}, el("label", {}, caixa, el("span", {}, el("b", {textContent: a.texto}), ` ${a.motivo}`)), comCerteza("Tirar", () => agir("tirar_ajuste", {id: a.id})));
    })],
};

// Qual tela mostrar vem do endereço: vazio, #criar ou #p12.
async function carregar(id) {
  const r = await pedir("ficha/ver", {id, condicoes: [...momentos]});
  if (r.erro) { dizer(r.erro, "erro"); location.hash = ""; return; }
  ficha = r.ficha;
  desenharFicha();
}
async function rotear() {
  document.querySelectorAll("dialog[open]").forEach(d => d.close());
  const onde = location.hash.slice(1);
  ficha = null;
  if (onde === "criar") desenharCriacao();
  else if (/^p\d+$/.test(onde)) await carregar(Number(onde.slice(1)));
  else desenharInicio();
  scrollTo(0, 0);
}
(async () => {
  const r = await pedir("ficha/inicio");
  if (r.erro) return $("principal").replaceChildren(aviso(r.erro, "erro"));
  cat = r.catalogo;
  personagens = r.personagens;
  addEventListener("hashchange", rotear);
  rotear();
})();
