"""Renderização local do resumo de planejamento; não consulta APIs nem grava eventos."""
from datetime import datetime
from io import BytesIO
from pathlib import Path
from math import isfinite
import os
from PIL import Image, ImageDraw, ImageFont
from versao import VERSAO

W=1080
BG='#111714'; INK='#F5F6F2'; MUTED='#AFBFB5'; ACC='#C5FA75'; TILE='#22352B'; LINE='#35463C'
LABELS={'FAVORAVEL':('FAVORÁVEL',ACC),'ATENCAO':('ATENÇÃO','#FFD08A'),'DESFAVORAVEL':('DESFAVORÁVEL','#FFA7A0'),'INCONCLUSIVO':('INCONCLUSIVO','#D4DCE4'),'NAO_APLICAVEL':('NÃO APLICÁVEL','#B5C5BD')}

def font(size,bold=False):
    win=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    candidates=[win/('bahnschrift.ttf' if bold else 'segoeui.ttf'),win/('segoeuib.ttf' if bold else 'segoeui.ttf'),Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')]
    for p in candidates:
        if p.exists(): return ImageFont.truetype(str(p),size)
    try: return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
    except OSError: return ImageFont.load_default(size=size)

def clean(value,limit=400):
    if value is None: return 'Não informado'
    return ' '.join(str(value).split())[:limit] or 'Não informado'

def num(value):
    if isinstance(value,(int,float)) and not isinstance(value,bool) and isfinite(value): return value
    return None

def val(value,unit):
    n=num(value)
    return (f'{n:g}'.replace('.',',')+unit) if n is not None else 'N/D'

def label(v): return LABELS.get(v, LABELS['INCONCLUSIVO'])
def dt(v):
    try:
        d=datetime.fromisoformat(v)
        if d.utcoffset() is None: return 'Horário sem fuso'
        return d.strftime('%d/%m %H:%M')+' (UTC'+d.strftime('%z')[:3]+':'+d.strftime('%z')[3:]+')'
    except (TypeError,ValueError): return 'Não informado'

def weather_rows(evaluation):
    if not isinstance(evaluation,dict): return []
    rows=[]
    for key in ('origem','destino'):
        if isinstance(evaluation.get(key),dict): rows.extend(weather_rows(evaluation[key]))
    for row in evaluation.get('avaliacoes',[]) or []:
        if isinstance(row,dict) and isinstance(row.get('dados_meteorologicos'),dict): rows.append(row['dados_meteorologicos'])
    return rows

def metric(rows,key,unit,rng=False):
    values=[num(x.get(key)) for x in rows]; values=[v for v in values if v is not None]
    if not values:return 'N/D'
    if rng and min(values)!=max(values):return val(min(values),'')+'–'+val(max(values),unit)
    return val(max(values),unit)

def pontos_temperatura(evaluation):
    """Retorna pontos reais do início dos intervalos do treino, sem interpolar lacunas."""
    if not isinstance(evaluation,dict): return []
    pontos={}
    for row in evaluation.get('avaliacoes',[]) or []:
        if not isinstance(row,dict): continue
        dados=row.get('dados_meteorologicos') or {}
        if not isinstance(dados,dict): continue
        t=num(dados.get('temperatura_c'))
        try: inicio=datetime.fromisoformat(row.get('inicio'))
        except (TypeError,ValueError): continue
        if inicio.utcoffset() is None or t is None: continue
        pontos[inicio]=t
    return sorted(pontos.items())

def renderizar_cartao(plano:dict, origem:str='', destino:str='', agenda:dict|None=None, demonstracao:bool=False)->bytes:
    """Recebe o retorno de planejar_treino, com agenda opcional; resumo, não nova avaliação."""
    if not isinstance(plano,dict) or 'erro' in plano or not isinstance(plano.get('horarios'),dict) or not isinstance(plano.get('avaliacoes'),dict):
        raise ValueError('Forneça um planejamento válido, sem erro, retornado por planejar_treino.')
    h=plano['horarios']; av=plano['avaliacoes']; status,color=label(plano.get('classificacao_final'))
    # Desenho com altura adaptável e quebra de linhas medida, sem truncar avisos usuais.
    im=Image.new('RGB',(W,6000),BG); d=ImageDraw.Draw(im); y=54
    def text(s,x,yy,size=28,col=INK,bold=False):d.text((x,yy),s,font=font(size,bold),fill=col)
    def wrap(s,size,width,bold=False):
        f=font(size,bold); lines=[]; line=''
        for word in clean(s,1000).split():
            if d.textlength(word,font=f)>width:
                if line:lines.append(line); line=''
                part=''
                for char in word:
                    if d.textlength(part+char,font=f)>width:lines.append(part);part=char
                    else:part+=char
                line=part;continue
            t=(line+' '+word).strip()
            if d.textlength(t,font=f)>width and line:lines.append(line);line=word
            else:line=t
        if line:lines.append(line)
        return lines
    def para(s,x,yy,size=28,col=MUTED,width=952,bold=False):
        for line in wrap(s,size,width,bold):text(line,x,yy,size,col,bold);yy+=size+11
        return yy
    def section(s):
        nonlocal y
        y+=22;text(s,64,y,23,ACC,True);y+=44
    def item(s):
        nonlocal y
        y=para(s,64,y,26,MUTED,952)+5
    text('DÁ PRA IR?',64,y,38,ACC,True)
    text('V'+VERSAO+'  /  PERFORMANCE',650,y+10,19,MUTED,True)
    d.line((64,y+57,1016,y+57),fill=LINE,width=2);y+=78
    if demonstracao:text('DEMONSTRAÇÃO  /  DADOS SIMULADOS',64,y,23,'#FFD08A',True);y+=44
    text('SEU PRÓXIMO MOVIMENTO',64,y,23,MUTED,True);y+=40
    y=para(clean(plano.get('modalidade')).capitalize()+'  /  '+clean(plano.get('intensidade')),64,y,58,INK,952,True)+10
    y=para(clean(plano.get('ambiente')).capitalize()+'  •  '+('a pé' if plano.get('transporte')=='pe' else clean(plano.get('transporte'))),64,y,28,MUTED)+8
    y=para('Origem: '+(clean(origem,150) if origem else 'Não informada')+'  |  Destino: '+(clean(destino,150) if destino else 'Não informado'),64,y,24,MUTED)+18
    d.rounded_rectangle((64,y,1016,y+155),radius=32,fill=TILE)
    d.rounded_rectangle((88,y+27,96,y+128),radius=4,fill=color)
    text('AVALIAÇÃO EXPERIMENTAL',120,y+22,22,MUTED,True);text(status,120,y+56,56,color,True);y+=183
    rows=weather_rows(av.get('treino',{}))
    rain=[num(r.get('probabilidade_chuva_pct')) for r in rows]
    rain=[r for r in rain if r is not None and 0<=r<=100]
    rain=max(rain) if rain else None
    text('01  /  INDICADORES DO TREINO',64,y,23,ACC,True);y+=43
    def center(value,cx,yy,size,col=INK,bold=False):
        f=font(size,bold);d.text((cx-d.textlength(value,font=f)/2,yy),value,font=f,fill=col)
    for i,(name,value,sub) in enumerate([('CHUVA',val(rain,'%'),'máx. no treino'),('TEMPERATURA',metric(rows,'temperatura_c','°C',True),'faixa no treino'),('DURAÇÃO',val(plano.get('duracao_treino_min'),' min'),'atividade')]):
        x=64+i*320;cx=x+156
        d.rounded_rectangle((x,y,x+312,y+220),radius=26,fill=TILE)
        if i==0:
            box=(cx-62,y+18,cx+62,y+142)
            if rain is not None:
                d.arc(box,0,360,fill=LINE,width=12)
                if rain>0:d.arc(box,-90,-90+360*rain/100,fill=ACC,width=12)
            center(value,cx,y+58,38,ACC,True)
        else:
            size=44
            while d.textlength(value,font=font(size,True))>284 and size>18:size-=2
            center(value,cx,y+62,size,INK,True)
        center(name,cx,y+155,21,MUTED,True);center(sub,cx,y+182,19,MUTED)
    y+=245
    pontos=pontos_temperatura(av.get('treino',{}))
    if len(pontos)>=2:
        text('02  /  TEMPERATURA POR INTERVALO',64,y,23,ACC,True);y+=43
        top=y;d.rounded_rectangle((64,y,1016,y+265),radius=28,fill=TILE)
        vals=[v for _,v in pontos];lo=min(vals);hi=max(vals);span=max(hi-lo,2)
        base=lo-(span-(hi-lo))/2
        t0=pontos[0][0];dur=(pontos[-1][0]-t0).total_seconds()
        coords=[(140+800*(t-t0).total_seconds()/dur,top+165-105*(v-base)/span) for t,v in pontos]
        for gy in [top+60,top+112,top+165]:d.line((112,gy,970,gy),fill=LINE,width=2)
        for i in range(1,len(coords)):
            if (pontos[i][0]-pontos[i-1][0]).total_seconds()<=3600:
                d.line((coords[i-1],coords[i]),fill=ACC,width=5)
        last_x=-1000
        for i,((t,v),(xx,yy)) in enumerate(zip(pontos,coords)):
            d.ellipse((xx-6,yy-6,xx+6,yy+6),fill=ACC)
            if i==len(pontos)-1 or (xx-last_x>=125 and (i==0 or coords[-1][0]-xx>=125)):
                last_x=xx
                center(val(v,'°'),xx,yy-37,21,INK,True)
                center(t.astimezone(pontos[0][0].tzinfo).strftime('%H:%M'),xx,top+190,21,MUTED)
        center('Início dos intervalos retornados  •  linha apenas para leitura visual',540,top+230,19,MUTED)
        y+=286
    else:
        y=para('Série temporal insuficiente para gráfico; indicadores mostram apenas os dados disponíveis.',64,y,23,MUTED)+8
    section('03  /  SUA JORNADA')
    journey_top=y
    for stage,display,start,end,route in [('ida','IDA','saida','inicio_treino','rota_ida'),('treino','TREINO','inicio_treino','fim_treino',None),('volta','VOLTA','fim_treino','chegada','rota_volta')]:
        ev=av.get(stage,{}) if isinstance(av.get(stage),dict) else {}; st,cl=label(ev.get('classificacao')); r=plano.get(route,{}) if route else {};r=r if isinstance(r,dict) else {}
        top=y; y+=24;d.rounded_rectangle((80,y,92,y+35),radius=6,fill=cl);text(display,110,y,29,INK,True);text(st,575,y+4,24,cl,True);y+=51
        y=para(dt(h.get(start))+'  →  '+dt(h.get(end)),90,y,24,MUTED,900)+4
        y=para((val(r.get('distancia_km'),' km')+'  /  '+val(r.get('duracao_minutos'),' min')) if route else 'Duração: '+val(plano.get('duracao_treino_min'),' min'),90,y,27,INK,900,True)+4
        rows=weather_rows(ev)
        if rows:
            y=para('Temperatura '+metric(rows,'temperatura_c',' °C',True)+'  •  Sensação '+metric(rows,'sensacao_termica_c',' °C',True),90,y,24,MUTED,900)
            y=para('Chuva até '+metric(rows,'probabilidade_chuva_pct','%')+'  •  Tempestade até '+metric(rows,'probabilidade_tempestade_pct','%'),90,y,24,MUTED,900)
            y=para('Vento até '+metric(rows,'vento_kmh',' km/h')+'  •  Precipitação por intervalo até '+metric(rows,'precipitacao_mm',' mm'),90,y,24,MUTED,900)
            cond=sorted({clean(row.get('condicao'),100) for row in rows if row.get('condicao')})
            if cond:y=para('Condições: '+', '.join(cond),90,y,24,MUTED,900)
        def resultados(obj):
            if not isinstance(obj,dict):return []
            res=[r.get('resultado',{}) for r in obj.get('avaliacoes',[]) if isinstance(r,dict)]
            for k in ('origem','destino'):res.extend(resultados(obj.get(k)))
            return res
        motivos=sorted({clean(m) for a in resultados(ev) for m in a.get('motivos',[]) if isinstance(a,dict)})
        faltas=sorted({clean(m) for a in resultados(ev) for m in a.get('dados_ausentes',[]) if isinstance(a,dict)})
        if motivos:y=para('Motivos: '+ '; '.join(motivos),90,y,23,MUTED,900)
        if faltas:y=para('Dados ausentes: '+', '.join(faltas),90,y,23,'#FFD08A',900)
        cov=ev.get('cobertura_completa');y=para('Cobertura meteorológica: '+('completa' if cov is True else 'incompleta' if cov is False else 'não aplicável ou não informada'),90,y,23,MUTED,900)
        for warning in (r.get('avisos') or []):y=para('Aviso: '+clean(warning),90,y,23,'#FFD08A',900)
        y+=18;d.rounded_rectangle((64,top,1016,y),radius=26,outline=LINE,width=2);y+=18
    d.line((42,journey_top+40,42,y-58),fill=LINE,width=3)
    for yy in [journey_top+40,y-58]: d.ellipse((36,yy-6,48,yy+6),fill=ACC)
    section('04  /  AGENDA E CONFIRMAÇÃO')
    agenda=agenda if isinstance(agenda,dict) else {}
    if 'erro' in agenda: item('Agenda: consulta indisponível — '+clean(agenda['erro']))
    elif agenda.get('conflito_identificado') is True:item('Agenda principal: conflito identificado. Não agendar.')
    elif agenda.get('conflito_identificado') is False:
        try:
            a=datetime.fromisoformat(agenda['inicio_consultado']); b=datetime.fromisoformat(agenda['fim_consultado']); start=datetime.fromisoformat(h['saida']);end=datetime.fromisoformat(h['chegada']);covers=a<=start and b>=end
        except (KeyError,ValueError,TypeError):covers=False
        item('Agenda principal: sem conflito no intervalo consultado.' if covers else 'Agenda: consulta não cobre toda a janela; disponibilidade incerta.')
    else:item('Agenda: não consultada ou disponibilidade não confirmada.')
    if agenda.get('inicio_consultado') and agenda.get('fim_consultado'):item('Consulta: '+dt(agenda['inicio_consultado'])+' até '+dt(agenda['fim_consultado']))
    if agenda.get('aviso'):item(agenda['aviso'])
    item('Nenhum agendamento é executado por este cartão. Confirme o planejamento e autorize separadamente pelo terminal.')
    section('05  /  ALTERNATIVAS E PRÓXIMOS PASSOS')
    rec=plano.get('recomendacoes',{});rec=rec if isinstance(rec,dict) else {}
    item(rec.get('mensagem','Nenhuma recomendação informada.'))
    for a in (rec.get('alternativas') or []):item('• '+clean(a))
    if rec.get('aviso'):item(rec['aviso'])
    section('06  /  LIMITES E FONTES')
    item(plano.get('aviso','Planejamento experimental. Confira as condições reais antes de sair.'))
    if plano.get('erros_meteorologicos'):item('Atenção: há falhas na consulta meteorológica. Não trate ausência de dados como condição favorável.')
    item('Fontes informadas: '+', '.join(map(str,plano.get('fontes',[]) or []))+(' / Google Calendar API' if agenda.get('fonte')=='Google Calendar API' else ''))
    item('Resumo visual dos retornos fornecidos; não verifica a origem dos dados. N/D = não disponível. Não é garantia de segurança.')
    if y+76>im.height:raise ValueError('Resumo longo demais para o cartão; reduza entradas de apresentação.')
    y+=12;d.line((64,y,1016,y),fill=LINE,width=2);y+=20;text('DÁ PRA IR?  •  MCP LOCAL  •  PROJETO ACADÊMICO',64,y,19,MUTED,True);y+=52
    out=BytesIO();im.crop((0,0,W,y)).save(out,'PNG',optimize=True);return out.getvalue()


def renderizar_resposta(titulo: str, blocos: list[dict]) -> bytes:
    """Cartão de consulta, confirmação ou erro; texto já selecionado pelo agente."""
    if not isinstance(blocos,list) or not 1<=len(blocos)<=24:
        raise ValueError('Informe entre 1 e 24 blocos.')
    im=Image.new('RGB',(W,6000),BG); d=ImageDraw.Draw(im); y=55
    def escrever(valor, x, size, cor, bold=False):
        nonlocal y
        f=font(size,bold); line=''; width=W-x-64
        for palavra in str(valor).split():
            if d.textlength(palavra,font=f)>width:
                for ch in palavra:
                    if d.textlength(line+ch,font=f)>width:
                        d.text((x,y),line,font=f,fill=cor);y+=size+13;line=''
                    line+=ch
                continue
            novo=(line+' '+palavra).strip()
            if d.textlength(novo,font=f)>width:
                d.text((x,y),line,font=f,fill=cor);y+=size+13;line=palavra
            else:line=novo
        if line:d.text((x,y),line,font=f,fill=cor);y+=size+13
        if y>5850:raise ValueError('Cartão longo demais; divida o conteúdo em cartões.')
    escrever('DÁ PRA IR?  /  V'+VERSAO,64,30,ACC,True); y+=16
    escrever('TRAINING INTELLIGENCE',64,20,MUTED,True);y+=10
    escrever(clean(titulo,150),64,51,INK,True);y+=14
    for b in blocos:
        if not isinstance(b,dict) or not isinstance(b.get('texto'),str):raise ValueError('Bloco inválido.')
        if len(b['texto'])>1600:raise ValueError('Divida blocos muito longos.')
        top=y;y+=25
        escrever(clean(b.get('titulo'),120),92,26,ACC,True)
        escrever(b['texto'],92,30,INK);y+=22
        d.rounded_rectangle((64,top,1016,y),radius=26,outline=LINE,width=2);y+=14
    escrever('MCP LOCAL  •  DADOS INFORMADOS PELO AGENTE',64,20,MUTED,True);y+=20
    out=BytesIO();im.crop((0,0,W,y)).save(out,'PNG',optimize=True);return out.getvalue()
