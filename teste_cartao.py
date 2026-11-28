"""Teste offline do renderizador e exemplo deliberadamente simulado."""
from io import BytesIO
from pathlib import Path
from PIL import Image
from cartao import renderizar_cartao, renderizar_resposta, pontos_temperatura
import unittest

def exemplo():
    clima={'condicao':'Parcialmente nublado','temperatura_c':23.4,'sensacao_termica_c':25.5,'probabilidade_chuva_pct':27,'probabilidade_tempestade_pct':12,'precipitacao_mm':0.4,'vento_kmh':10}
    trecho={'classificacao':'ATENCAO','cobertura_completa':True,'avaliacoes':[{'dados_meteorologicos':clima}]}
    rota={'distancia_km':3.66,'duracao_minutos':51.2,'avisos':['Rota pode conter caminhos sem infraestrutura adequada ao transporte.']}
    plano={'modalidade':'corrida','ambiente':'externo','transporte':'pe','duracao_treino_min':30,'intensidade':'moderada','horarios':{'saida':'2026-11-25T18:08:48-03:00','inicio_treino':'2026-11-25T19:00:00-03:00','fim_treino':'2026-11-25T19:30:00-03:00','chegada':'2026-11-25T20:21:12-03:00'},'rota_ida':rota,'rota_volta':rota,'avaliacoes':{'ida':trecho,'treino':trecho,'volta':trecho},'classificacao_final':'ATENCAO','recomendacoes':{'mensagem':'Reavalie as condições antes de sair.','alternativas':['Buscar outro horário e consultar a previsão correspondente.','Considerar atividade interna, se houver estrutura disponível.']},'fontes':['Google Routes API','Google Weather API'],'aviso':'Exemplo simulado. Clima avaliado nos extremos do trajeto; tempos estimados. Observe alertas oficiais.'}
    plano['horarios'].update(saida='2026-11-25T17:53:48-03:00',inicio_treino='2026-11-25T18:45:00-03:00',fim_treino='2026-11-25T19:15:00-03:00',chegada='2026-11-25T20:06:12-03:00')
    plano['avaliacoes']['treino']={**trecho,'avaliacoes':[{'inicio':'2026-11-25T18:00:00-03:00','dados_meteorologicos':{**clima,'temperatura_c':24.1}},{'inicio':'2026-11-25T19:00:00-03:00','dados_meteorologicos':clima}]}
    agenda={'fonte':'Google Calendar API','conflito_identificado':False,'inicio_consultado':plano['horarios']['saida'],'fim_consultado':plano['horarios']['chegada']}
    return plano,agenda

class Cartao(unittest.TestCase):
    def test_png(self):
        p,a=exemplo();data=renderizar_cartao(p,'Av. Paulista, 1578','Parque da Aclimação',a,True)
        self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'));im=Image.open(BytesIO(data));self.assertEqual(im.width,1080);self.assertGreater(im.height,1500);im.verify()
    def test_serie(self):
        p,_=exemplo(); self.assertEqual([v for _,v in pontos_temperatura(p['avaliacoes']['treino'])],[24.1,23.4])
        self.assertEqual(pontos_temperatura({'avaliacoes':[{'dados_meteorologicos':{'temperatura_c':23}},{'inicio':'2026-11-25T19:00:00','dados_meteorologicos':{'temperatura_c':24}}]}),[])
    def test_sem_dados(self):
        p,_=exemplo();p['avaliacoes']={}; self.assertGreater(len(renderizar_cartao(p)),1000)
    def test_sem_agenda(self):
        p,_=exemplo();self.assertGreater(len(renderizar_cartao(p)),1000)
    def test_resposta(self):
        data=renderizar_resposta('Confirme o destino',[{'titulo':'Opção 1','texto':'Parque da Aclimação — escolha o destino.'}]); im=Image.open(BytesIO(data));self.assertEqual(im.width,1080);im.verify()
    def test_resposta_invalida(self):
        with self.assertRaises(ValueError):renderizar_resposta('Teste',[])
    def test_erro(self):
        with self.assertRaises(ValueError):renderizar_cartao({'erro':'teste'})

if __name__=='__main__':
    import sys
    if '--demo' in sys.argv:
        p,a=exemplo();path=Path(__file__).parent/'documentacao'/'Cartao_demonstracao.png';path.parent.mkdir(exist_ok=True);path.write_bytes(renderizar_cartao(p,'Av. Paulista, 1578','Parque da Aclimação',a,True));print(path)
    else:unittest.main(verbosity=2)
