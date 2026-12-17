const formulario = document.getElementById("formulario");
const botaoAvaliar = document.getElementById("avaliar");
const resultado = document.getElementById("resultado");
const lista = document.getElementById("lista");

const camposNumericos = ["age", "ejection_fraction", "serum_creatinine", "serum_sodium",
  "creatinine_phosphokinase", "platelets"];
const camposCheckbox = ["anaemia", "high_blood_pressure"];

function mostrarResultado(classe, titulo, texto, porcentagem = 0) {
  resultado.className = "card resultado " + classe;
  document.getElementById("resultado-titulo").textContent = titulo;
  document.getElementById("resultado-texto").textContent = texto;
  document.getElementById("barra-valor").style.width = porcentagem + "%";
}

function marcarErro(campo, temErro) {
  campo.closest(".campo").classList.toggle("erro", temErro);
}

function lerFormulario() {
  const dados = { nome: formulario.nome.value.trim() };
  let valido = true;

  marcarErro(formulario.nome, dados.nome === "");
  if (dados.nome === "") valido = false;

  for (const nome of camposNumericos) {
    const campo = formulario[nome];
    const ok = campo.value !== "" && campo.checkValidity();
    marcarErro(campo, !ok);
    if (!ok) valido = false;
    dados[nome] = Number(campo.value);
  }

  for (const nome of camposCheckbox) {
    dados[nome] = formulario[nome].checked ? 1 : 0;
  }

  return valido ? dados : null;
}

function formatarData(texto) {
  return new Date(texto).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

function adicionarNaTabela(paciente) {
  const linha = document.createElement("tr");
  const risco = paciente.obito === 1 ? "alto" : "baixo";
  const valores = [
    paciente.nome,
    paciente.age,
    paciente.ejection_fraction + "%",
    paciente.serum_creatinine,
    paciente.serum_sodium,
  ];

  for (const valor of valores) {
    const celula = document.createElement("td");
    celula.textContent = valor;
    linha.appendChild(celula);
  }

  const celulaRisco = document.createElement("td");
  celulaRisco.innerHTML = `<span class="risco ${risco}">${risco} (${Math.round(paciente.probabilidade * 100)}%)</span>`;
  linha.appendChild(celulaRisco);

  const celulaData = document.createElement("td");
  celulaData.textContent = formatarData(paciente.data_avaliacao);
  linha.appendChild(celulaData);

  const celulaExcluir = document.createElement("td");
  const botao = document.createElement("button");
  botao.className = "excluir";
  botao.title = "Remover paciente";
  botao.textContent = "×";
  botao.onclick = () => removerPaciente(paciente.nome, linha);
  celulaExcluir.appendChild(botao);
  linha.appendChild(celulaExcluir);

  lista.prepend(linha);
  atualizarMensagemVazia();
}

function atualizarMensagemVazia() {
  document.getElementById("lista-vazia").style.display = lista.children.length ? "none" : "block";
}

async function carregarPacientes() {
  try {
    const resposta = await fetch("/pacientes");
    const pacientes = await resposta.json();
    pacientes.reverse().forEach(adicionarNaTabela);
  } catch (erro) {
    console.error(erro);
  }
  atualizarMensagemVazia();
}

async function removerPaciente(nome, linha) {
  if (!confirm(`Remover o paciente ${nome}?`)) return;

  const resposta = await fetch("/paciente?nome=" + encodeURIComponent(nome), { method: "DELETE" });
  if (resposta.ok) {
    linha.remove();
    atualizarMensagemVazia();
  } else {
    alert("Não foi possível remover o paciente.");
  }
}

async function avaliar(evento) {
  evento.preventDefault();

  const dados = lerFormulario();
  if (!dados) {
    mostrarResultado("aviso", "Confira os campos", "Há campos vazios ou com valores fora da faixa aceita.");
    return;
  }

  botaoAvaliar.disabled = true;
  try {
    const resposta = await fetch("/paciente", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dados),
    });
    const corpo = await resposta.json();

    if (!resposta.ok) {
      const mensagem = typeof corpo.detail === "string" ? corpo.detail : "Os dados enviados não são válidos.";
      mostrarResultado("aviso", "Não foi possível avaliar", mensagem);
      return;
    }

    const porcentagem = Math.round(corpo.probabilidade * 100);
    if (corpo.obito === 1) {
      mostrarResultado("alto", "Risco alto de óbito", `Probabilidade estimada: ${porcentagem}%`, porcentagem);
    } else {
      mostrarResultado("baixo", "Risco baixo de óbito", `Probabilidade estimada: ${porcentagem}%`, porcentagem);
    }
    adicionarNaTabela(corpo);
  } catch (erro) {
    mostrarResultado("aviso", "Erro de conexão", "Verifique se a API está rodando com python run.py.");
  } finally {
    botaoAvaliar.disabled = false;
  }
}

formulario.addEventListener("submit", avaliar);
formulario.addEventListener("reset", () => {
  document.querySelectorAll(".campo.erro").forEach((campo) => campo.classList.remove("erro"));
  mostrarResultado("", "Aguardando dados", "Preencha o formulário e clique em Avaliar risco.");
});

carregarPacientes();
