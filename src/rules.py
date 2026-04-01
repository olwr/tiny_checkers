from src.move import Move
from settings import BOARD_SIZE, PLAYER1, PLAYER2

# ------------------------------------------------------------------ #
#  Interface principal                                                  #
# ------------------------------------------------------------------ #

def get_legal_moves(pieces: list, current_player: int) -> list[Move]:
    """
    Retorna todos os movimentos legais do jogador atual.

    Prioridade:
    1. Se existirem capturas disponíveis, SOMENTE capturas são retornadas
       (captura obrigatória). Entre capturas, retorna apenas as que capturam
       o MAIOR número de peças (Lei da Maioria).
    2. Se não houver capturas, retorna movimentos simples.
    """
    board_map = _build_map(pieces)
    my_pieces = [p for p in pieces if p.player == current_player and p.alive]

    # Coleta todas as capturas possíveis
    all_captures: list[Move] = []
    for piece in my_pieces:
        caps = _get_captures(piece, board_map)
        all_captures.extend(caps)

    if all_captures:
        # Lei da Maioria: manter apenas as que capturam mais peças
        max_caps = max(m.capture_count() for m in all_captures)
        return [m for m in all_captures if m.capture_count() == max_caps]

    # Sem capturas: movimentos simples
    all_moves: list[Move] = []
    for piece in my_pieces:
        moves = _get_simple_moves(piece, board_map)
        all_moves.extend(moves)
    return all_moves


def get_moves_for_piece(piece, pieces: list) -> list[Move]:
    """
    Retorna os movimentos legais para UMA peça específica,
    respeitando a obrigatoriedade de captura global.
    """
    all_legal = get_legal_moves(pieces, piece.player)
    return [m for m in all_legal if m.start == (piece.row, piece.col)]


# ------------------------------------------------------------------ #
#  Funções internas                                                     #
# ------------------------------------------------------------------ #

def _build_map(pieces: list) -> dict:
    """
    Constrói um dicionário {(row, col): Piece} com todas as peças vivas.
    """
    return {(p.row, p.col): p for p in pieces if p.alive}


def _get_simple_moves(piece, board_map: dict) -> list[Move]:
    """Movimentos simples (sem captura) para pedra ou dama."""
    moves = []
    if piece.is_king:
        moves = _king_simple_moves(piece, board_map)
    else:
        moves = _stone_simple_moves(piece, board_map)
    return moves


def _stone_simple_moves(piece, board_map: dict) -> list[Move]:
    """
    Pedra: move apenas para frente (em relação ao seu jogador),
    uma casa diagonal de cada vez.
    PLAYER1 avança subindo no tabuleiro (row diminui).
    PLAYER2 avança descendo (row aumenta).
    """
    direction = -1 if piece.player == PLAYER1 else 1
    moves = []
    for dc in (-1, 1):
        nr = piece.row + direction
        nc = piece.col + dc
        if _in_bounds(nr, nc) and (nr, nc) not in board_map:
            moves.append(Move(start=(piece.row, piece.col), end=(nr, nc)))
    return moves


def _king_simple_moves(piece, board_map: dict) -> list[Move]:
    """
    Dama: move para frente E para trás, quantas casas quiser,
    em qualquer diagonal, desde que o caminho esteja livre.
    Não pode saltar peças da mesma cor.
    """
    moves = []
    for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        r, c = piece.row + dr, piece.col + dc
        while _in_bounds(r, c) and (r, c) not in board_map:
            moves.append(Move(start=(piece.row, piece.col), end=(r, c)))
            r += dr
            c += dc
    return moves


def _get_captures(piece, board_map: dict) -> list[Move]:
    """
    Gera todas as sequências de captura possíveis para uma peça,
    incluindo capturas múltiplas encadeadas.
    Aplica as regras:
    - Não pode capturar a mesma peça duas vezes no mesmo lance
    - Não pode pular dois inimigos consecutivos (dois juntos na mesma diagonal)
    - Peças capturadas só são removidas após o lance completo
    """
    results = []
    start_move = Move(start=(piece.row, piece.col), end=(piece.row, piece.col))
    _capture_dfs(piece, piece.row, piece.col, board_map,
                 already_captured=set(), current_move=start_move, results=results)
    return results


def _capture_dfs(piece, row: int, col: int, board_map: dict,
                 already_captured: set, current_move: Move, results: list):
    """
    Busca em profundidade (DFS) para encontrar todas as sequências de captura.

    Parâmetros:
      row, col          : posição atual da peça durante a busca
      board_map         : estado atual do tabuleiro
      already_captured  : set de (row, col) de peças já capturadas neste lance
      current_move      : lance sendo construído
      results           : lista de lances completos encontrados
    """
    found_continuation = False

    directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

    if piece.is_king:
        # Dama: verifica capturas em toda a extensão da diagonal
        for dr, dc in directions:
            # Avança até encontrar uma peça ou borda
            r, c = row + dr, col + dc
            while _in_bounds(r, c) and (r, c) not in board_map:
                r += dr
                c += dc
            # Encontrou uma peça na diagonal?
            if not _in_bounds(r, c):
                continue
            target = board_map.get((r, c))
            if target is None:
                continue
            if target.player == piece.player:
                continue   # peça aliada — não pode saltar
            if (r, c) in already_captured:
                continue   # já capturada neste lance — regra: não captura 2x

            # Verifica se há casa livre após o alvo (em qualquer distância)
            land_r, land_c = r + dr, c + dc
            while _in_bounds(land_r, land_c) and (
                    (land_r, land_c) not in board_map or
                    (land_r, land_c) in already_captured):
                if not _in_bounds(land_r, land_c):
                    break
                occ = board_map.get((land_r, land_c))
                if occ is not None and (land_r, land_c) not in already_captured:
                    break   # bloqueia outra peça viva

                # Posição de pouso válida — tenta continuar a sequência
                new_captured = already_captured | {(r, c)}
                new_move = Move(
                    start=current_move.start,
                    end=(land_r, land_c),
                    path=current_move.path + [(land_r, land_c)],
                    captures=current_move.captures + [board_map[(r, c)]]
                )
                # Simula o board_map com a peça capturada "fantasma" (ainda no tabuleiro)
                _capture_dfs(piece, land_r, land_c, board_map,
                             new_captured, new_move, results)
                found_continuation = True
                land_r += dr
                land_c += dc

    else:
        # Pedra: captura em todas as diagonais (frente e trás), 1 casa
        for dr, dc in directions:
            tr, tc = row + dr, col + dc          # posição do alvo
            lr, lc = row + 2 * dr, col + 2 * dc # posição de pouso

            if not _in_bounds(tr, tc) or not _in_bounds(lr, lc):
                continue
            target = board_map.get((tr, tc))
            if target is None or target.player == piece.player:
                continue
            if (tr, tc) in already_captured:
                continue   # não captura 2x a mesma peça

            # Pouso: deve estar vazia. Peças capturadas no mesmo lance
            # ainda ocupam fisicamente o tabuleiro até o fim da sequência,
            # portanto bloqueiam como qualquer outra. A única exceção é
            # a própria posição original da peça em movimento.
            occupant = board_map.get((lr, lc))
            if occupant is not None and occupant is not piece:
                continue

            new_captured = already_captured | {(tr, tc)}
            new_move = Move(
                start=current_move.start,
                end=(lr, lc),
                path=current_move.path + [(lr, lc)],
                captures=current_move.captures + [target]
            )
            _capture_dfs(piece, lr, lc, board_map,
                         new_captured, new_move, results)
            found_continuation = True

    # Se não encontrou continuação, o lance atual está completo
    if not found_continuation and current_move.is_capture:
        results.append(current_move)


def _in_bounds(row: int, col: int) -> bool:
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE