// O que as duas telas usam: criar elementos, falar com o programa e montar formulários.
"use strict";
let listas = {};  // as opções que os campos citam pelo nome
const $ = id => document.getElementById(id);

function el(tag, props = {}, ...filhos) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...filhos.filter(x => x !== null && x !== undefined));
  return e;
}
async function pedir(acao, dados = {}) {
  try {
    const r = await fetch("/" + acao, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(dados)});
    return await r.json();
  } catch {
    return {erro: "A tela perdeu o contato com o programa. Abra de novo o \"Abrir fichas\"."};
  }
}
let contador = 0;

// Um grupo de campos: a coisa inteira, ou uma linha dentro dela (um bônus, um poder da trilha).
class Grupo {
  constructor(lista, respostas = {}, pai = null) {
    this.pai = pai;
    this.partes = [];  // as linhas de dentro já perguntam por ele enquanto é montado
    this.partes = lista.map(campo => ({campo, ...this.desenhar(campo, respostas[campo.nome] ?? campo.padrao ?? "")}));
    this.el = el("div", {className: "grupo"}, ...this.partes.map(p => p.el));
    this.el.addEventListener("input", () => this.mostrar());
    this.mostrar();
  }
  desenhar(campo, valor) {
    const id = "c" + (++contador), ajuda = campo.ajuda ? el("small", {textContent: campo.ajuda}) : null;
    const rotulo = (tag = "label") => el(tag, {textContent: campo.rotulo, htmlFor: id, className: (tag === "label" ? "" : "rotulo") + (campo.obrigatorio ? " falta" : "")});
    const opcoes = () => (typeof campo.opcoes === "string" ? listas[campo.opcoes] : campo.opcoes).map(o => Array.isArray(o) ? o : [o, o]);
    if (campo.tipo === "marcar") {
      const caixa = el("input", {type: "checkbox", id, checked: valor === true});
      return {el: el("div", {className: "marcar" + (campo.inteiro ? " inteiro" : "")}, el("label", {}, caixa, campo.rotulo)), ler: () => caixa.checked};
    }
    if (campo.tipo === "varios") {
      const caixas = opcoes().map(([v, t]) => [v, t, el("input", {type: "checkbox", checked: valor.includes(v)})]);
      return {el: el("div", {className: "inteiro", role: "group", ariaLabel: campo.rotulo}, rotulo("div"), el("div", {className: "varios"}, ...caixas.map(([, t, c]) => el("label", {}, c, t))), ajuda),
              ler: () => caixas.filter(x => x[2].checked).map(x => x[0])};
    }
    if (campo.tipo === "passo") {
      const numero = el("input", {type: "text", id, value: valor, inputMode: "numeric"});
      const mudar = quanto => {
        numero.value = Math.min(Math.max((parseInt(numero.value) || 0) + quanto, campo.minimo), campo.maximo);
        numero.dispatchEvent(new Event("input", {bubbles: true}));
      };
      const botao = (sinal, quanto, nome) => el("button", {type: "button", textContent: sinal, ariaLabel: `${nome} ${campo.rotulo}`, onclick: () => mudar(quanto)});
      return {el: el("div", {}, rotulo(), el("div", {className: "passo"}, botao("–", -1, "Diminuir"), numero, botao("+", 1, "Aumentar")), ajuda), ler: () => numero.value};
    }
    if (campo.tipo === "linhas") return this.desenharLinhas(campo, valor || [], rotulo, ajuda);
    let entrada;
    if (campo.tipo === "lista") {
      entrada = el("select", {id});
      const todas = opcoes(), grupos = {};
      if (!todas.some(o => o[0] === "")) entrada.append(new Option("escolha", ""));
      for (const [v, t, g] of todas) {
        if (g && !grupos[g]) entrada.append(grupos[g] = el("optgroup", {label: g}));
        (g ? grupos[g] : entrada).append(new Option(t, v));
      }
      entrada.value = valor;
      if (entrada.selectedIndex < 0) entrada.value = "";
    } else if (campo.tipo === "longo") entrada = el("textarea", {id, value: valor});
    else entrada = el("input", {type: "text", id, value: valor, inputMode: campo.tipo === "numero" ? "numeric" : "text"});
    return {el: el("div", {className: campo.tipo === "longo" ? "inteiro" : ""}, rotulo(), entrada, ajuda), ler: () => entrada.value};
  }
  desenharLinhas(campo, valores, rotulo, ajuda) {
    const linhas = [], lugar = el("div");
    const por = valor => {
      const grupo = new Grupo(campo.campos, valor, this), caixa = el("div", {className: "linha"}, grupo.el);
      const linha = {grupo, caixa};
      if (!campo.fixas) caixa.append(el("div", {className: "pe"}, el("button", {type: "button", className: "leve", textContent: "Tirar", onclick: () => {
        linhas.splice(linhas.indexOf(linha), 1); caixa.remove();
      }})));
      linhas.push(linha); lugar.append(caixa);
    };
    if (campo.fixas && !valores.length) valores = [{}];
    valores.forEach(por);
    const mais = campo.fixas ? null : el("button", {type: "button", textContent: "Adicionar", onclick: () => por({}), ariaLabel: "Adicionar em " + campo.rotulo});
    return {el: el("div", {className: "inteiro"}, rotulo("div"), lugar, mais, ajuda ? el("div", {}, ajuda) : null),
            ler: () => linhas.map(l => l.grupo.ler()), mudou: () => linhas.forEach(l => l.grupo.mostrar())};
  }
  valor(nome) { return this.partes.find(p => p.campo.nome === nome)?.ler(); }
  // "_uso" pergunta ao grupo de fora: o bônus quer saber se o poder tem uso ativo.
  aparece(campo) {
    return Object.entries(campo.se ?? {}).every(([nome, valores]) => valores.includes(nome[0] === "_" ? this.pai?.valor(nome.slice(1)) : this.valor(nome)));
  }
  mostrar() { for (const p of this.partes) { p.el.hidden = !this.aparece(p.campo); p.mudou?.(); } }
  ler() { return Object.fromEntries(this.partes.filter(p => !p.el.hidden).map(p => [p.campo.nome, p.ler()])); }
}

const aviso = (texto, tipo) => el("div", {className: "aviso " + tipo, textContent: texto, role: tipo === "erro" ? "alert" : "status"});
