"""Testes locais com respostas externas simuladas; não usa credenciais reais."""
import unittest
from unittest.mock import Mock, patch
import requests
import daprair as d
from regras import avaliar_condicoes

class Regressao(unittest.TestCase):
    def setUp(self):
        self.key = patch.object(d, 'API_KEY', 'teste-ficticio')
        self.key.start()
        self.addCleanup(self.key.stop)
        self.get = patch.object(d.requests, 'get').start()
        self.post = patch.object(d.requests, 'post').start()
        self.addCleanup(patch.stopall)

    def resposta(self, mock, dados, status=200):
        mock.return_value = Mock(status_code=status)
        mock.return_value.json.return_value = dados

    def test_limites_sem_rede(self):
        for h in [0, 25, True, 1.5]:
            self.assertIn('erro', d.consultar_previsao(horas=h))
        self.assertIn('erro', d.consultar_previsao(latitude=91))
        for q in [0, 11, True, 1.5]:
            self.assertIn('erro', d.buscar_locais_esportivos('parque', q))
        self.assertIn('erro', d.buscar_locais_esportivos('parque', tipo_local='invalid'))
        self.assertIn('erro', d.calcular_rota(0, 0, 1, 1, 'nenhum'))
        self.get.assert_not_called(); self.post.assert_not_called()

    def test_sem_chave(self):
        with patch.object(d, 'API_KEY', None):
            self.assertIn('erro', d.consultar_previsao())
            self.assertIn('erro', d.localizar_endereco('Rua teste'))
            self.assertIn('erro', d.buscar_locais_esportivos('Parque'))
            self.assertIn('erro', d.calcular_rota(0,0,1,1))
        self.get.assert_not_called(); self.post.assert_not_called()

    def test_falha_weather(self):
        self.resposta(self.get, {}, 429)
        self.assertEqual(d.consultar_previsao()['status_http'], 429)
        self.get.side_effect = requests.Timeout()
        self.assertIn('erro', d.consultar_previsao())

    def test_resposta_invalida(self):
        self.resposta(self.get, None)
        self.assertIn('erro', d.consultar_previsao())
        self.assertIn('erro', d.localizar_endereco('Rua teste'))
        self.resposta(self.post, None)
        self.assertIn('erro', d.buscar_locais_esportivos('Parque'))
        self.assertIn('erro', d.calcular_rota(0,0,1,1))

    def test_places_confirmacao(self):
        self.resposta(self.post, {'places': [{'displayName': {'text':'Parque teste'}, 'types':['park'], 'location': {'latitude':1,'longitude':2}}, {'types':['stadium'],'location':{'latitude':3,'longitude':4}}]})
        r = d.buscar_locais_esportivos('Parque teste', tipo_local='park')
        self.assertTrue(r['confirmacao_necessaria'])
        self.assertEqual(r['total_resultados'], 1)
        self.assertEqual(r['resultados_descartados'], 1)
        self.assertTrue(self.post.call_args.kwargs['json']['strictTypeFiltering'])

    def test_rota(self):
        self.resposta(self.post, {'routes':[{'distanceMeters':3657,'duration':'3073s'}]})
        r=d.calcular_rota(0,0,1,1)
        self.assertEqual(r['distancia_km'],3.66)
        self.assertEqual(r['duracao_minutos'],51.2)
        for dur in ['NaNs','-1s','infs']:
            self.resposta(self.post, {'routes':[{'distanceMeters':1,'duration':dur}]})
            self.assertIn('erro', d.calcular_rota(0,0,1,1))

    def test_clima_invalido(self):
        for valor in [float('nan'),float('inf'),-1,'alto']:
            r=avaliar_condicoes({'vento_kmh':valor},'corrida','externo','pe')
            self.assertEqual(r['classificacao'],'INCONCLUSIVO')
        self.assertIn('erro', d.avaliar_atividade('corrida','externo','pe', vento_kmh=float('inf')))

    def test_sem_deslocamento(self):
        r=d.calcular_rota(0,0,0,0,'nenhum')
        self.assertEqual(r['duracao_segundos'],0)
        self.post.assert_not_called()

if __name__ == '__main__':
    unittest.main(verbosity=2)
