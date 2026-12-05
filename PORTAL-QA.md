# Portal Medita — revisão de 4 de dezembro de 2026

## Escopo
Portal institucional e documentação, não uma certificação do software.
19 páginas do portal (incluindo 404), 18 URLs indexáveis, identidade compartilhada, temas claro/escuro, navegação adaptável e demonstração web independente. O arquivo de verificação Google Search Console existente foi preservado.

## Evidências
- Validação estrutural: 19 páginas, 822 referências internas/externas e recursos inspecionados; 52 ocorrências de imagens com dimensões e texto alternativo; sem referências locais ausentes, IDs duplicados ou âncoras internas inválidas.
- Chrome: 57 verificações de layout (19 páginas x 360/768/1366 px); 10 asserções funcionais sobre prévia independente, apresentação, tela preta, quadro, desfazer, limpar, busca do guia, tema e menu móvel.
- axe-core 4.10.3: 38 verificações (19 páginas em claro 1366 px e escuro 320 px); nenhuma violação automatizada detectada nas regras WCAG 2.0/2.1 A/AA selecionadas; revisão manual ainda necessária.
- Capturas reais revisadas visualmente. Presenter 1.1.0a11: pacote Windows instalado e iniciado em Wine. Remote: imagens 1.0.0. Design: imagens do laboratório 39, não representações simuladas da versão 49.
- Histórico 1.0.0 e seus seis arquivos de distribuição/hash confirmados no GitHub Releases.
- Sem analytics ou scripts externos no portal; tema salvo no navegador e demonstração local. Tally, GitHub e links de compartilhamento são destinos externos.
- Série 1.1 continua privada; pacote histórico não é apresentado como versão estável atual. Nenhum binário privado, credencial, captura de câmera, QR de emparelhamento ou dado pessoal foi incluído.

## Repetir verificações
Python com beautifulsoup4: python3 tools/check_portal.py. JavaScript: node --check portal.js.
Para os testes locais no Chrome, iniciar um perfil temporário com remote debugging exclusivamente em loopback, porta 9227, abrindo a página index.html local; executar tools/browser_qa.py com Python e websocket-client e uma pasta de resultados. tools/accessibility_qa.py usa também axe-core 4.10.3 extraído em axe/package/axe.min.js dentro dessa pasta. Não publicar a pasta de resultados ou o perfil temporário.

## Pendências
Auditoria humana de acessibilidade e usabilidade, medição de Core Web Vitals em campo, indexação/visitas verificadas e revisão periódica de conteúdo. A qualificação física Windows, regressão Linux e câmeras Android são atividades do produto, não do portal.
