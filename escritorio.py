# escritorio.py — quando nao vem o nome do advogado, os textos falam do escritorio (marca) e nao de um "advogado titular".
import re
def escritorio(s, M, G):
    Mr = re.escape(M)
    s = re.sub(Mr + r' é (?:o advogado titular|a advogada titular) do escritório, com atuação em ([^<.]*)\.',
               lambda m: 'O escritório ' + M + ' atua em ' + m.group(1).replace(' e atendimento também em ', ' e atende também em ') + '.', s)
    s = re.sub(r'(<h2 id="qm-h">' + Mr + r', <em>)advogad[oa] em ', r'\1advocacia em ', s)
    for t in ('Advogado titular', 'Advogada titular'):
        s = s.replace(t + ' da ' + M, G + ' da ' + M).replace(t + ' do ' + M, G + ' do ' + M)
        s = s.replace('<dt>' + t + '</dt><dd>' + M + '</dd>', '<dt>Escritório</dt><dd>' + M + '</dd>')
    s = re.sub(r'(Advogad[oa]) titular · OAB', r'Escritório de advocacia · OAB', s)
    s = re.sub(r'\bAdvogad[oa] · OAB', 'Advocacia · OAB', s)
    s = s.replace(M + ', advogado titular', M + ', escritório de advocacia').replace(M + ', advogada titular', M + ', escritório de advocacia')
    s = s.replace('Marca do advogado ' + M, 'Marca de ' + M).replace('Marca da advogada ' + M, 'Marca de ' + M)
    if re.search(r'(Advogados|Associados)$', M):  # nome no plural: "site dos X Advogados"
        s = s.replace('site da ' + M, 'site de ' + M).replace('site%20da%20' + M.replace(' ', '%20'), 'site%20de%20' + M.replace(' ', '%20'))
    s = s.replace(M + ' ' + M, M)
    return s
