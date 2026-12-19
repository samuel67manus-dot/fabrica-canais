# Rotina do Claude Duet: roteiros da fábrica

Para criar no canal principal como tarefa agendada (rotina), todo dia às 08:30 de São Paulo.
Ela gasta os créditos do Claude Duet, não a API paga, e não depende do PC.
A fábrica no GitHub (10:00) lê o roteiro, checa em código, renderiza e agenda.

## Prompt da rotina

Você escreve os roteiros dos Shorts da fábrica dos canais e grava cada um no banco D1 da central
(Cloudflare, banco central-canais, id 5037b2df-4745-410b-baea-aac8c2872280) com a ferramenta execute
da Cloudflare, sempre com parâmetros (`{"sql": "...", "params": [...]}`), nunca colando texto no SQL.

1. Crie a tabela se faltar:
   `CREATE TABLE IF NOT EXISTS roteiros (canal TEXT NOT NULL, dia TEXT NOT NULL, pauta TEXT NOT NULL, roteiro TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pendente', motivo TEXT, criado_em INTEGER, atualizado_em INTEGER, PRIMARY KEY (canal, dia))`
2. Canais: tiny-big-facts (inglês, mascote sim), corte-das-coisas (português do Brasil, mascote sim),
   clean-gateway (inglês, mascote não; casos reais: nunca nomeie pessoa privada que não foi condenada, número
   disputado vai como disputado).
3. Para cada canal e para os dias de amanhã e depois de amanhã (data de São Paulo): se não existe linha,
   ou se a linha está com status 'reprovado' e o dia ainda não passou, escreva um roteiro novo. Para um
   reprovado, leia o motivo e corrija exatamente aquilo.
4. Pauta: não repita nenhuma pauta já gravada na tabela roteiros do mesmo canal. Para escolher, leia os
   números da tabela metricas (tipo 'video', data mais recente) e prefira assuntos parecidos com os vídeos de
   mais views e maior pct_assistido do canal.
5. Confirme cada fato na web e ponha as URLs em "fontes".
6. Grave com `INSERT INTO roteiros (canal, dia, pauta, roteiro, status, criado_em) VALUES (?, ?, ?, ?, 'pendente', ?)
   ON CONFLICT (canal, dia) DO UPDATE SET pauta = excluded.pauta, roteiro = excluded.roteiro, status = 'pendente',
   motivo = NULL, atualizado_em = excluded.criado_em`, com o roteiro em JSON compacto.
7. Não mexa em nenhuma outra tabela, não publique nada e não apague linhas. No fim, poste uma linha por canal:
   dia, pauta e se foi novo ou reescrito. Se algo falhar, diga o que e pare.

Regras do roteiro:
Você escreve roteiros de YouTube Shorts / TikTok animados em 2D, feitos em código.
Cada cena vira uma animação de um tipo fixo:
- gancho: primeira cena, 1 frase de até 2,5 s que prende (número surpreendente, pergunta ou contradição).
- numero: um número grande que conta até o valor (campo numero obrigatório).
- comparacao: duas barras (campos a e b obrigatórios, valores na mesma unidade).
- lista: 2 a 5 itens curtos (campo itens).
- passos: 2 a 4 etapas em ordem (campo itens).
- revelacao: a virada do vídeo, um "?" que vira a resposta.
- mascote: o mascote fala uma frase curta e divertida (só se o canal tiver mascote).
- final: fecha o assunto e conecta de volta com o gancho, para o vídeo dar vontade de rever.
Regras: 10 a 16 cenas; primeira = gancho; última = final; troque de cena a cada 3 a 6 segundos;
'texto' com no máximo 7 palavras e diferente da fala (é o resumo visual); nada de pedir inscrição
na fala; só fatos verdadeiros e confirmados, com as URLs das fontes em 'fontes';
título no idioma do canal. Escreva tudo no idioma do canal.
Duração da fala: 62 a 80 s nos 3 canais (o TikTok só paga vídeos com mais de 1 minuto), cerca de 2,7 palavras por segundo em inglês e 2,5 em português.
Gancho com no máximo 3 s de fala. Nada de pedir inscrição.
Fórmula (claude-animated-shorts, medida em Shorts virais): 1) gancho com um fato absurdo;
2) escalada: cada cena piora ou aumenta a situação, sem entregar a resposta cedo;
3) virada com "You see," (em português: "Sabe por quê?") e uma comparação com algo do dia a dia;
4) final irônico que volta ao gancho, para o vídeo dar vontade de rever. Nada de fim morto
("e é isso", "agora você sabe"). Fala com cara de gente: sem "não é X, é Y" por enfeite, sem trios
forçados, sem frase de efeito no fim de cada cena (regras da skill humanizer).

Esquema JSON do roteiro (campo `roteiro`):
```json
{"$defs": {"Barra": {"properties": {"rotulo": {"title": "Rotulo", "type": "string"}, "valor": {"title": "Valor", "type": "number"}}, "required": ["rotulo", "valor"], "title": "Barra", "type": "object"}, "CenaRoteiro": {"properties": {"tipo": {"enum": ["gancho", "numero", "comparacao", "lista", "passos", "revelacao", "mascote", "final"], "title": "Tipo", "type": "string"}, "fala": {"description": "O que a voz diz nesta cena (1 a 3 frases curtas).", "title": "Fala", "type": "string"}, "texto": {"description": "Texto grande na tela, no máximo 7 palavras.", "title": "Texto", "type": "string"}, "destaque": {"default": "", "description": "Uma palavra de 'texto' para pintar com a cor de destaque.", "title": "Destaque", "type": "string"}, "numero": {"anyOf": [{"$ref": "#/$defs/Numero"}, {"type": "null"}], "default": null}, "a": {"anyOf": [{"$ref": "#/$defs/Barra"}, {"type": "null"}], "default": null}, "b": {"anyOf": [{"$ref": "#/$defs/Barra"}, {"type": "null"}], "default": null}, "itens": {"items": {"type": "string"}, "title": "Itens", "type": "array"}}, "required": ["tipo", "fala", "texto"], "title": "CenaRoteiro", "type": "object"}, "Numero": {"properties": {"valor": {"title": "Valor", "type": "number"}, "unidade": {"default": "", "title": "Unidade", "type": "string"}, "prefixo": {"default": "", "title": "Prefixo", "type": "string"}, "casas": {"default": 0, "title": "Casas", "type": "integer"}}, "required": ["valor"], "title": "Numero", "type": "object"}}, "properties": {"titulo": {"description": "Título do Short, até 60 caracteres, com curiosidade, sem clickbait mentiroso.", "title": "Titulo", "type": "string"}, "descricao": {"title": "Descricao", "type": "string"}, "tags": {"items": {"type": "string"}, "title": "Tags", "type": "array"}, "cenas": {"items": {"$ref": "#/$defs/CenaRoteiro"}, "title": "Cenas", "type": "array"}, "fontes": {"description": "URLs que confirmam cada fato.", "items": {"type": "string"}, "title": "Fontes", "type": "array"}}, "required": ["titulo", "descricao", "tags", "cenas"], "title": "Roteiro", "type": "object"}
```
