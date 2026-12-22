"""Renderiza apenas os níveis de atividade públicos, sem autenticação."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen


class Calendario(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dias = {}

    def handle_starttag(self, tag, attrs):
        dados = dict(attrs)
        if 'data-date' in dados and 'data-level' in dados:
            self.dias[date.fromisoformat(dados['data-date'])] = int(dados['data-level'])


cal = Calendario()
with urlopen('https://github.com/users/Athus27/contributions', timeout=30) as resposta:
    cal.feed(resposta.read().decode())
fim = max(cal.dias)
inicio = fim - timedelta(days=(fim.weekday()+1)%7 + 25*7)
if any(inicio + timedelta(days=i) not in cal.dias for i in range((fim-inicio).days+1)):
    raise ValueError('Calendário incompleto. Mantendo a última versão.')
cores = ['#263849', '#0e6145', '#119867', '#37cc88', '#a1f7b4']
meses = 'jan fev mar abr mai jun jul ago set out nov dez'.split()
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 113" width="495" role="img">',
       '<title>Contribuições públicas até '+fim.strftime('%d/%m/%Y')+'</title>',
       '<rect width="330" height="113" rx="9" fill="#101d2b"/>']
for i in range((fim-inicio).days+1):
    dia = inicio + timedelta(days=i)
    x, y = 10 + i//7*12, 21 + i%7*12
    if i%7 == 0 and dia.day <= 7 and x <= 299:
        svg.append(f'<text x="{x}" y="14" font-family="sans-serif" font-size="10" fill="#dae6f1">{meses[dia.month-1]}</text>')
    svg.append(f'<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{cores[cal.dias[dia]]}"/>')
Path('atividade.svg').write_text('\n'.join(svg+['</svg>','']))
