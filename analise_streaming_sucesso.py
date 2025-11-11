import os
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional

import pandas as pd


@dataclass
class PlatformStats:
    name: str
    ratings: Counter
    ratings_movie: Counter
    ratings_show: Counter
    genres: Counter
    movie_genres: Counter
    show_genres: Counter
    movie_duration_bins: Dict[str, float]
    show_seasons_bins: Dict[str, float]


def tokenize_listed_in(value: str) -> List[str]:
    if pd.isna(value) or not value:
        return []
    return [t.strip() for t in str(value).split(',') if t.strip()]


def parse_duration_minutes(value: str) -> Optional[int]:
    if pd.isna(value) or not value:
        return None
    s = str(value)
    if 'min' in s:
        num = ''.join(ch for ch in s if ch.isdigit())
        try:
            return int(num) if num else None
        except Exception:
            return None
    return None


def parse_seasons(value: str) -> Optional[int]:
    if pd.isna(value) or not value:
        return None
    s = str(value)
    if 'Season' in s:
        num = ''.join(ch for ch in s if ch.isdigit())
        try:
            return int(num) if num else None
        except Exception:
            return None
    return None


def bin_movie_duration(minutes: int) -> str:
    if minutes < 90:
        return '<90'
    if minutes <= 120:
        return '90-120'
    return '>120'


def bin_show_seasons(seasons: int) -> str:
    if seasons <= 1:
        return '1'
    if seasons <= 3:
        return '2-3'
    return '4+'


def profile_platform(name: str, df: pd.DataFrame) -> PlatformStats:
    ratings = Counter(df['rating'].fillna(''))

    movies = df[df['type'] == 'Movie'].copy()
    shows = df[df['type'] == 'TV Show'].copy()

    ratings_movie = Counter(movies['rating'].fillna(''))
    ratings_show = Counter(shows['rating'].fillna(''))

    genres = Counter()
    movie_genres = Counter()
    show_genres = Counter()

    for tokens in df['listed_in'].apply(tokenize_listed_in):
        genres.update(tokens)
    for tokens in movies['listed_in'].apply(tokenize_listed_in):
        movie_genres.update(tokens)
    for tokens in shows['listed_in'].apply(tokenize_listed_in):
        show_genres.update(tokens)

    movies['minutes'] = movies['duration'].apply(parse_duration_minutes)
    m_bins = Counter()
    for m in movies['minutes'].dropna().astype(int):
        m_bins.update([bin_movie_duration(m)])
    total_m = sum(m_bins.values()) or 1
    movie_duration_bins = {k: round(100.0 * v / total_m, 3) for k, v in m_bins.items()}

    shows['seasons'] = shows['duration'].apply(parse_seasons)
    s_bins = Counter()
    for s in shows['seasons'].dropna().astype(int):
        s_bins.update([bin_show_seasons(s)])
    total_s = sum(s_bins.values()) or 1
    show_seasons_bins = {k: round(100.0 * v / total_s, 3) for k, v in s_bins.items()}

    return PlatformStats(
        name=name,
        ratings=ratings,
        ratings_movie=ratings_movie,
        ratings_show=ratings_show,
        genres=genres,
        movie_genres=movie_genres,
        show_genres=show_genres,
        movie_duration_bins=movie_duration_bins,
        show_seasons_bins=show_seasons_bins,
    )


def get_env_float(name: str, default: float) -> float:
    try:
        val = os.environ.get(name)
        return float(val) if val is not None and val != '' else default
    except Exception:
        return default


def get_env_int(name: str, default: int) -> int:
    try:
        val = os.environ.get(name)
        return int(val) if val is not None and val != '' else default
    except Exception:
        return default


def score_proposal(stats: PlatformStats,
                   tags: List[str],
                   rating: str,
                   is_movie: bool,
                   duration_bin: Optional[str] = None,
                   seasons_bin: Optional[str] = None,
                   novelty_cap: Optional[float] = None) -> float:
    w_genre = get_env_float('WEIGHT_GENRE', 60.0)
    w_rating = get_env_float('WEIGHT_RATING', 25.0)
    w_form = get_env_float('WEIGHT_FORM', 15.0)
    if novelty_cap is None:
        novelty_cap = get_env_float('NOVELTY_CAP', 96.0)

    g_counter = stats.movie_genres if is_movie else stats.show_genres
    r_counter = stats.ratings_movie if is_movie else stats.ratings_show

    top_genre_count = max(g_counter.values() or [1])
    genre_ratio = 0.0
    for t in tags:
        cnt = g_counter.get(t, 0)
        genre_ratio = max(genre_ratio, (cnt / top_genre_count) if top_genre_count else 0.0)
    genre_score = w_genre * genre_ratio

    top_rating_count = max(r_counter.values() or [1])
    r_cnt = r_counter.get(rating, 0)
    rating_ratio = (r_cnt / top_rating_count) if top_rating_count else 0.0
    rating_score = w_rating * rating_ratio

    if is_movie:
        if not duration_bin:
            duration_bin = max(stats.movie_duration_bins.items(), key=lambda kv: kv[1])[
                0] if stats.movie_duration_bins else '90-120'
        bin_val = stats.movie_duration_bins.get(duration_bin, 0.0)
        top_bin_val = max(stats.movie_duration_bins.values() or [1.0])
        form_ratio = (bin_val / top_bin_val) if top_bin_val else 0.0
    else:
        if not seasons_bin:
            seasons_bin = max(stats.show_seasons_bins.items(), key=lambda kv: kv[1])[
                0] if stats.show_seasons_bins else '1'
        bin_val = stats.show_seasons_bins.get(seasons_bin, 0.0)
        top_bin_val = max(stats.show_seasons_bins.values() or [1.0])
        form_ratio = (bin_val / top_bin_val) if top_bin_val else 0.0

    form_score = w_form * form_ratio

    score = genre_score + rating_score + form_score
    score = min(score, novelty_cap)
    return round(score, 1)


def _most_common_nonempty(counter: Counter, n: int = 1) -> List[str]:
    items = [k for k, _ in counter.most_common() if str(k).strip()]
    return items[:n]


def select_top_genres(stats: PlatformStats, is_movie: bool, n: int = 2) -> List[str]:
    g_counter = stats.movie_genres if is_movie else stats.show_genres
    return _most_common_nonempty(g_counter, n) or _most_common_nonempty(stats.genres, n)


def select_top_rating(stats: PlatformStats, is_movie: bool) -> str:
    r_counter = stats.ratings_movie if is_movie else stats.ratings_show
    top = _most_common_nonempty(r_counter, 1)
    if top:
        return top[0]
    top_global = _most_common_nonempty(stats.ratings, 1)
    return top_global[0] if top_global else ''


def select_dominant_bin(stats: PlatformStats, is_movie: bool) -> str:
    if is_movie:
        return max(stats.movie_duration_bins.items(), key=lambda kv: kv[1])[
            0] if stats.movie_duration_bins else '90-120'
    else:
        return max(stats.show_seasons_bins.items(), key=lambda kv: kv[1])[0] if stats.show_seasons_bins else '1'


def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    expected = {'show_id', 'type', 'title', 'director', 'cast', 'country', 'date_added', 'release_year', 'rating',
                'duration', 'listed_in', 'description'}
    missing = [c for c in expected if c not in df.columns]
    if missing:
        df.columns = [str(c).strip() for c in df.columns]
    return df


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    files = {
        'Netflix': os.path.join(root, 'netflix_titles.csv'),
        'Disney+': os.path.join(root, 'disney_plus_titles.csv'),
        'Amazon Prime': os.path.join(root, 'amazon_prime_titles.csv'),
    }

    datasets = {}
    for name, path in files.items():
        if not os.path.exists(path):
            raise FileNotFoundError(f'Arquivo não encontrado: {path}')
        datasets[name] = load_csv(path)

    profiles: Dict[str, PlatformStats] = {}
    for name, df in datasets.items():
        profiles[name] = profile_platform(name, df)

    proposals = [
        # Netflix
        {
            'platform': 'Netflix', 'type': 'Movie', 'title': 'Sombras de Vidro',
            'synopsis': 'Uma arquiteta insiste em reconstruir sua cidade após um desastre, mas descobre segredos que a colocam sob mira de uma conspiração.',
        },
        {
            'platform': 'Netflix', 'type': 'TV Show', 'title': 'Código Vermelho',
            'synopsis': 'Uma equipe de resposta a crises desvenda ameaças em tempo real, enquanto seus próprios passados vêm à tona.',
        },
        # Disney+
        {
            'platform': 'Disney+', 'type': 'Movie', 'title': 'O Guardião das Estrelas',
            'synopsis': 'Um aprendiz de zelador espacial perde as constelações e precisa trazê-las de volta antes que a Terra esqueça como sonhar.',
        },
        {
            'platform': 'Disney+', 'type': 'TV Show', 'title': 'Lendas da Academia',
            'synopsis': 'Em uma escola para exploradores, quatro amigos encaram missões e aprendizados sobre coragem, amizade e imaginação.',
        },
        # Amazon Prime
        {
            'platform': 'Amazon Prime', 'type': 'Movie', 'title': 'Vértice',
            'synopsis': 'Após um ataque cibernético, um auditor financeiro descobre uma rede de manipulação global e precisa decidir a quem salvar.',
        },
        {
            'platform': 'Amazon Prime', 'type': 'TV Show', 'title': 'Linha de Fogo',
            'synopsis': 'Paramédicos em uma grande metrópole enfrentam emergências extremas e dilemas morais enquanto uma série de incêndios criminosos assola a cidade.',
        },
    ]

    rows = []
    for p in proposals:
        stats = profiles[p['platform']]
        is_movie = p['type'] == 'Movie'
        n_genres = get_env_int('GENRES_PER_MOVIE', 2) if is_movie else get_env_int('GENRES_PER_SHOW', 3)
        tags = select_top_genres(stats, is_movie, n=n_genres)
        rating = select_top_rating(stats, is_movie)
        form_bin = select_dominant_bin(stats, is_movie)
        duration_bin = form_bin if is_movie else None
        seasons_bin = None if is_movie else form_bin

        score = score_proposal(
            stats,
            tags=tags,
            rating=rating,
            is_movie=is_movie,
            duration_bin=duration_bin,
            seasons_bin=seasons_bin,
        )
        rows.append({
            'plataforma': p['platform'],
            'tipo': p['type'],
            'nome': p['title'],
            'genero': ', '.join(tags),
            'sinopse': p['synopsis'],
            'publico_alvo_rating': rating,
            'formato_bin': form_bin,
            'sucesso': f"{score}%",
        })

    out_df = pd.DataFrame(rows)
    out_csv = os.path.join(root, 'propostas.csv')
    out_df.to_csv(out_csv, index=False, encoding='utf-8')

    def fmt_top(counter: Counter, n=8) -> str:
        pairs = counter.most_common(n)
        return '\n'.join([f"- {k}: {v}" for k, v in pairs])

    lines: List[str] = []
    lines.append('# Relatório de Análise e Propostas\n')
    for name, stats in profiles.items():
        lines.append(f"## {name}\n")
        lines.append('Campos analisados:')
        lines.append('Top ratings:')
        lines.append(fmt_top(stats.ratings, 8))
        lines.append('Top gêneros:')
        lines.append(fmt_top(stats.genres, 12))
        if stats.movie_duration_bins:
            lines.append('Distribuição de duração de filmes (bins %):')
            for k, v in sorted(stats.movie_duration_bins.items()):
                lines.append(f"- {k}: {v}%")
        if stats.show_seasons_bins:
            lines.append('Distribuição de temporadas de séries (bins %):')
            for k, v in sorted(stats.show_seasons_bins.items()):
                lines.append(f"- {k}: {v}%")
        lines.append('')

    lines.append('## Propostas com % de sucesso (heurística baseada em frequência de gêneros, ratings e forma)\n')
    lines.append(
        'Nota: gêneros, rating e bin de formato foram selecionados automaticamente com base nos dados de cada plataforma/tipo (top N gêneros por tipo, rating mais frequente por tipo e bin dominante de duração/temporadas).')
    lines.append(
        'Parâmetros configuráveis por variáveis de ambiente: WEIGHT_GENRE (padrão 60), WEIGHT_RATING (25), WEIGHT_FORM (15), NOVELTY_CAP (96), GENRES_PER_MOVIE (2), GENRES_PER_SHOW (3).')
    lines.append(out_df.to_markdown(index=False))

    report_path = os.path.join(root, 'relatorio.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"Arquivo gerado: {out_csv}")
    print(f"Relatório: {report_path}")


if __name__ == '__main__':
    main()
