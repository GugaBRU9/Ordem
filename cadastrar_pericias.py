"""Cria a tabela de perícias em dados/ordem.db e cadastra as 28 do Livro Base.

Pode rodar de novo sem medo: só insere o que falta, então correções feitas
direto no banco são mantidas.
"""

from contextlib import closing
from pathlib import Path

from banco import BANCO, conectar

TABELA = """
CREATE TABLE IF NOT EXISTS pericias (
    id               INTEGER PRIMARY KEY,
    nome             TEXT NOT NULL UNIQUE,
    descricao        TEXT NOT NULL,
    atributo_padrao  TEXT NOT NULL CHECK (atributo_padrao IN ('AGI', 'FOR', 'INT', 'PRE', 'VIG')),
    somente_treinada INTEGER NOT NULL CHECK (somente_treinada IN (0, 1)),
    sofre_carga      INTEGER NOT NULL CHECK (sofre_carga IN (0, 1)),
    usa_kit          INTEGER NOT NULL CHECK (usa_kit IN (0, 1))
) STRICT
"""

# O id nunca muda nem é reaproveitado: as fichas vão apontar para ele.
# O atributo padrão só preenche a ficha nova; quem manda na rolagem é a ficha.
# id, nome, atributo_padrao, somente_treinada, sofre_carga, usa_kit, descricao
PERICIAS = [
    (1, "Acrobacia", "AGI", 0, 1, 0,
     "Proezas de equilíbrio e agilidade: amortecer quedas, andar em superfícies precárias, "
     "escapar de amarras, levantar-se rápido, passar por espaços apertados ou por um inimigo."),
    (2, "Adestramento", "PRE", 1, 0, 0,
     "Lidar com animais: acalmar, cavalgar e fazer um animal cumprir tarefas para as quais foi treinado."),
    (3, "Artes", "PRE", 1, 0, 0,
     "Expressar-se por música, dança, escrita, pintura, atuação e outras artes. Serve para "
     "impressionar alguém e ganhar vantagem em perícias de Presença contra essa pessoa na cena."),
    (4, "Atletismo", "FOR", 0, 0, 0,
     "Façanhas físicas: correr, escalar, nadar e saltar. Só os testes de natação sofrem penalidade de carga."),
    (5, "Atualidades", "INT", 0, 0, 0,
     "Conhecimentos gerais, como política, esporte e entretenimento."),
    (6, "Ciências", "INT", 1, 0, 0,
     "Conhecimento de campos científicos, como matemática, física, química e biologia."),
    (7, "Crime", "AGI", 1, 1, 1,
     "Atividades ilícitas: arrombar fechaduras, furtar, ocultar objetos no corpo e sabotar "
     "dispositivos. Arrombar e sabotar exigem kit."),
    (8, "Diplomacia", "PRE", 0, 0, 0,
     "Convencer com lábia e argumentos: persuadir, mudar a atitude de um NPC e acalmar quem está enlouquecendo."),
    (9, "Enganação", "PRE", 0, 0, 1,
     "Manipular com blefes e trapaças: mentir, disfarçar-se, falsificar documentos, fintar, "
     "passar mensagens veladas e espalhar intrigas. O disfarce exige kit."),
    (10, "Fortitude", "VIG", 0, 0, 0,
     "Teste de resistência contra efeitos que exigem vitalidade, como doenças e venenos. "
     "Também mantém o fôlego ao correr ou sem respirar."),
    (11, "Furtividade", "AGI", 0, 1, 0,
     "Ser discreto: esconder-se e seguir alguém sem ser notado."),
    (12, "Iniciativa", "AGI", 0, 0, 0,
     "Velocidade de reação. Define a ordem dos turnos no começo de uma cena de ação."),
    (13, "Intimidação", "PRE", 0, 0, 0,
     "Assustar ou coagir outras pessoas. Todos os usos são efeitos de medo."),
    (14, "Intuição", "PRE", 0, 0, 0,
     "Empatia e sexto sentido: perceber mentiras e pressentir algo estranho em uma pessoa ou situação."),
    (15, "Investigação", "INT", 0, 0, 0,
     "Descobrir pistas e informações, interrogando pessoas ou procurando em um local."),
    (16, "Luta", "FOR", 0, 0, 0,
     "Ataques corpo a corpo. A DT é a Defesa do alvo."),
    (17, "Medicina", "INT", 0, 0, 1,
     "Tratar ferimentos, doenças e venenos: primeiros socorros em quem está morrendo, cuidados "
     "prolongados, necropsia e tratamento. Exige kit. Usar em si mesmo tem –1 dado."),
    (18, "Ocultismo", "INT", 1, 0, 0,
     "Estudo do paranormal: identificar criaturas, rituais e itens amaldiçoados e responder "
     "dúvidas sobre o Outro Lado."),
    (19, "Percepção", "PRE", 0, 0, 0,
     "Notar coisas com os sentidos, observando ou ouvindo."),
    (20, "Pilotagem", "AGI", 1, 0, 0,
     "Operar veículos terrestres e aquáticos. Veículos aéreos exigem grau veterano."),
    (21, "Pontaria", "AGI", 0, 0, 0,
     "Ataques à distância. A DT é a Defesa do alvo."),
    (22, "Profissão", "INT", 1, 0, 0,
     "Exercer uma profissão específica, definida com o mestre. Dá um item adicional por missão: "
     "categoria I se treinado, II se veterano e III se expert."),
    (23, "Reflexos", "AGI", 0, 0, 0,
     "Teste de resistência contra efeitos que exigem reação rápida, como armadilhas e explosões. "
     "Também serve para evitar fintas."),
    (24, "Religião", "PRE", 1, 0, 0,
     "Conhecimento de teologia e das religiões do mundo. Também permite acalmar quem está "
     "enlouquecendo e realizar ritos."),
    (25, "Sobrevivência", "INT", 0, 0, 0,
     "Guiar-se em regiões selvagens: montar acampamento, orientar-se, rastrear e identificar animais."),
    (26, "Tática", "INT", 1, 0, 0,
     "Educação militar: analisar o terreno em busca de vantagens e orientar um aliado para agir mais cedo."),
    (27, "Tecnologia", "INT", 1, 0, 1,
     "Eletrônica e informática avançadas: hackear, localizar arquivos, operar dispositivos e "
     "falsificar documentos eletrônicos. Operar dispositivos exige kit."),
    (28, "Vontade", "PRE", 0, 0, 0,
     "Teste de resistência contra efeitos que exigem determinação, como intimidação e rituais que "
     "afetam a mente. Também serve para conjurar rituais em condições adversas."),
]


def cadastrar(banco: Path = BANCO) -> int:
    """Insere as perícias que faltam e devolve quantas entraram."""
    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute(TABELA)
        antes = conexao.total_changes
        conexao.executemany(
            """INSERT INTO pericias
                   (id, nome, atributo_padrao, somente_treinada, sofre_carga, usa_kit, descricao)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT (id) DO NOTHING""",
            PERICIAS,
        )
        return conexao.total_changes - antes


if __name__ == "__main__":
    print(f"{cadastrar()} perícias novas em {BANCO}")
