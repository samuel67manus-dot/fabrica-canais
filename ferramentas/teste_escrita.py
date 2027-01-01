import json, os
from fabrica import roteiro
from fabrica.config import carregar_canal, escrita_nova
for slug, pauta, braco in (("corte-das-coisas", "Como a super cola endurece (água, não ar)", "A"), ("tiny-big-facts", "Why spiders don't stick to their own web", "B")):
    c = carregar_canal(slug); assert escrita_nova(c), "texto não abriu"
    ctx = ("Teste A/B do gancho, braço B: abra com um cenário na 2ª pessoa ('Se você...'/'Quando você...'/'If you...'/'When you...'), mecanismo_gancho 'cenario_voce'. O resto do vídeo segue as regras."
           if braco == "B" else "Teste A/B do gancho, braço A: abra com contradição ou número (não comece com 'Se você'/'Quando você'/'If you'/'When you').")
    fb = ""
    for v in (1, 2):
        r, por = roteiro.gerar_roteiro(c, pauta, ctx, fb, None); roteiro.consertar_gancho(r)
        e = roteiro.validar_roteiro(r, c, [], (), braco)
        print("##", slug, "volta", v, por, r.titulo, "|", r.cenas[0].texto); [print("  -", x.fala) for x in r.cenas]; print("  erros:", e)
        if not e: break
        fb = "; ".join(e) + "\nVersão reprovada (edite esta):\n" + roteiro.versao_anterior(r)
