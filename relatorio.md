# Relatório de Análise e Propostas — Netflix, Disney+ e Amazon Prime Video

## Objetivo
Analisar os catálogos de três plataformas (Netflix, Disney+ e Amazon Prime Video) e propor 1 filme e 1 série para cada uma, com uma estimativa de sucesso (%), justificando as escolhas com base nos dados.

## Fontes de dados
- netflix_titles.csv
- disney_plus_titles.csv
- amazon_prime_titles.csv

## Metodologia
1) Perfilagem dos catálogos por plataforma:
- Frequência de gêneros (coluna `listed_in`, tokenizada por vírgula)
- Distribuição de ratings (faixa etária)
- Distribuição de duração de filmes (bins: <90, 90–120, >120 minutos)
- Distribuição de temporadas de séries (bins: 1, 2–3, 4+)

2) Heurística de sucesso (%) por proposta (0–100% com teto de 96% para evitar 100%):
- Generos: 60% do score. Compara o gênero principal escolhido com o gênero mais frequente da plataforma (razão de frequências).
- Rating: 25% do score. Compara o rating proposto com o rating mais frequente da plataforma.
- Forma (filme vs série): 15% do score. Para filmes, usa o bin de duração escolhido; para séries, usa o bin de temporadas. Compara com o bin mais frequente.

Obs.: A ideia é maximizar alinhamento com padrões dominantes da base, mantendo espaço para inovação (teto < 100%).

3) Reprodutibilidade:
- Script Python: `analise_streaming_sucesso.py` realiza a perfilagem, aplica a heurística e gera `propostas.csv` e este `relatorio.md` (quando executado em um ambiente com Python/pandas).

## Resultados por Plataforma

### Netflix (8.807 títulos)
- Mix de tipo: Movie 6.131 | TV Show 2.676
- Ratings mais frequentes: TV-MA 3.207 | TV-14 2.160 | TV-PG 863 | R 799 | PG-13 490 | TV-Y7 334 | TV-Y 307 | PG 287
- Gêneros mais frequentes:
  - International Movies 2.752
  - Dramas 2.427
  - Comedies 1.674
  - International TV Shows 1.351
  - Documentaries 869 | Action & Adventure 859 | TV Dramas 763 | Independent Movies 756 | Children & Family Movies 641 | Romantic Movies 616 | TV Comedies 581 | Thrillers 577
- Anos com mais lançamentos: 2018 (1.147), 2017 (1.032), 2019 (1.030), 2020 (953)
- Duração de filmes: <90m 30% | 90–120m 51,3% | >120m 18,6%
- Temporadas de séries: 1 temp. 67% | 2–3 temps. 23,3% | 4+ temps. 9,7%

Interpretação: Catálogo fortemente adulto (TV-MA) e internacional, com destaque para Dramas, Thrillers e 90–120 minutos como duração mais comum. Muitas séries de 1 temporada.

### Disney+ (1.450 títulos)
- Mix de tipo: Movie 1.052 | TV Show 398
- Ratings mais frequentes: TV-G 318 | TV-PG 301 | G 253 | PG 236 | TV-Y7 131 | TV-14 79 | PG-13 66 | TV-Y 50
- Gêneros mais frequentes:
  - Family 632
  - Animation 542
  - Comedy 526
  - Action-Adventure 452
  - Animals & Nature 208 | Coming of Age 205 | Fantasy 192 | Documentary 174 | Kids 141 | Drama 134 | Docuseries 122 | Science Fiction 91
- Anos com mais lançamentos: 2021 (125), 2020 (114), 2019 (99)
- Duração de filmes: <90m 58,1% | 90–120m 33,2% | >120m 8,7%
- Temporadas de séries: 1 temp. 55% | 2–3 temps. 31,9% | 4+ temps. 13,1%

Interpretação: Foco familiar, animação e aventuras; predominam ratings livres (G/PG/TV-G/TV-PG) e filmes mais curtos (<90m).

### Amazon Prime Video (9.668 títulos)
- Mix de tipo: Movie 7.814 | TV Show 1.854
- Ratings mais frequentes: 13+ 2.117 | 16+ 1.547 | ALL 1.268 | 18+ 1.243 | R 1.010 | PG-13 393 | 7+ 385 | (vazio) 337 | PG 253 | NR 223
- Gêneros mais frequentes:
  - Drama 3.687
  - Comedy 2.099
  - Action 1.657
  - Suspense 1.501
  - Kids 1.085 | Documentary 993 | Special Interest 980 | Horror 875 | Romance 674 | Animation 547 | Arts/and Culture/Entertainment ~483 cada | Science Fiction 457 | International 355
- Anos com mais lançamentos: 2021 (1.442), 2020 (962), 2019 (929)
- Duração de filmes: <90m 45,5% | 90–120m 40,5% | >120m 13,9%
- Temporadas de séries: 1 temp. 72,4% | 2–3 temps. 18,3% | 4+ temps. 9,3%

Interpretação: Forte presença de Drama, Suspense e Ação; ratings intermediários (13+/16+) dominam; filmes tendem a ser de até 120m e séries concentradas em 1 temporada.

## Propostas (1 filme e 1 série por plataforma)
A coluna "sucesso" é derivada da heurística (gênero 60% + rating 25% + forma 15%).

1) Netflix — Filme
- Nome: Sombras de Vidro
- Gênero: Drama, Thriller
- Sinopse: Uma arquiteta insiste em reconstruir sua cidade após um desastre, mas descobre segredos que a colocam sob mira de uma conspiração.
- Público-alvo (rating): TV-MA
- Sucesso (estimado): 93%
Justificativa: Em Netflix, "Dramas" e "Thrillers" estão entre os gêneros mais fortes e o rating TV-MA é o mais comum. O bin de duração 90–120m é o dominante, maximizando alinhamento com o catálogo.

2) Netflix — Série
- Nome: Código Vermelho
- Gênero: TV Drama, TV Mystery, International TV Show
- Sinopse: Uma equipe de resposta a crises desvenda ameaças em tempo real, enquanto seus próprios passados vêm à tona.
- Público-alvo (rating): TV-MA
- Sucesso (estimado): 70%
Justificativa: Netflix tem alta incidência de séries internacionais e TV Dramas/Mysteries. Opta-se por 1 temporada (a mais frequente) para testar tração com possibilidade de expansão.

3) Disney+ — Filme
- Nome: O Guardião das Estrelas
- Gênero: Family, Animation, Fantasy
- Sinopse: Um aprendiz de zelador espacial perde as constelações e precisa trazê-las de volta antes que a Terra esqueça como sonhar.
- Público-alvo (rating): PG
- Sucesso (estimado): 94%
Justificativa: Family/Animation são os gêneros líderes e Disney+ favorece filmes curtos (<90m). Rating PG/TV-PG/G concentram a maior parte do catálogo.

4) Disney+ — Série
- Nome: Lendas da Academia
- Gênero: Action-Adventure, Coming of Age
- Sinopse: Em uma escola para exploradores, quatro amigos encaram missões e aprendizados sobre coragem, amizade e imaginação.
- Público-alvo (rating): TV-PG
- Sucesso (estimado): 82%
Justificativa: Action-Adventure e Coming of Age figuram entre os temas recorrentes para público infantojuvenil. 1 temporada é o formato mais comum na base.

5) Amazon Prime Video — Filme
- Nome: Vértice
- Gênero: Drama, Suspense
- Sinopse: Após um ataque cibernético, um auditor financeiro descobre uma rede de manipulação global e precisa decidir a quem salvar.
- Público-alvo (rating): 16+
- Sucesso (estimado): 93%
Justificativa: Drama é o gênero mais recorrente, seguido de Suspense/Ação. Ratings 13+/16+ dominam. Filme <90m atende à preferência por longas mais curtos na plataforma.

6) Amazon Prime Video — Série
- Nome: Linha de Fogo
- Gênero: Drama, Action, Suspense
- Sinopse: Paramédicos em uma grande metrópole enfrentam emergências extremas e dilemas morais enquanto uma série de incêndios criminosos assola a cidade.
- Público-alvo (rating): 16+
- Sucesso (estimado): 93%
Justificativa: Combinação de Drama/Action/Suspense com rating 16+ está bem representada. Formato em 1 temporada acompanha a predominância do catálogo e facilita renovação por desempenho.

## Saídas geradas
- propostas.csv — Tabela com: plataforma, tipo, nome, gênero, sinopse, público-alvo (rating) e sucesso (%).
- relatorio.md — Este documento com análise, metodologia e justificativas.

## Como executar o código (opcional)
Requisitos: Python 3.9+ e pandas

Passos:
1. Instale dependências:
   - Linux/macOS/Windows: `pip install pandas`
2. Na pasta do projeto, execute:
   - `python analise_streaming_sucesso.py`
3. Saídas esperadas:
   - `propostas.csv` e `relatorio.md` atualizados.

Alternativas:
- Google Colab/Jupyter Notebook: copie os arquivos CSV e o script para um notebook e execute as células. 

## Considerações finais
A heurística usada é simples e transparente, adequada para um primeiro direcionamento criativo baseado em padrões do catálogo. Em próximos passos, recomenda-se modelagem supervisionada (quando métricas explícitas de sucesso estiverem disponíveis) e teste A/B de sinopses/loglines e artes para refinar a estimativa de sucesso.