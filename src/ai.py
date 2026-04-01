from src.rules import get_legal_moves
from src.move import Move
from settings import PLAYER1, PLAYER2, BOARD_SIZE


# ------------------------------------------------------------------ #
#  Representação leve de peça para uso interno na IA                  #
#  Evita o custo de copy.deepcopy nos nós da árvore Minimax           #
# ------------------------------------------------------------------ #

class _P:
    """
    Cópia mínima de uma Piece para simulação interna da IA.
    __slots__ garante menor uso de memória e alocação mais rápida.
    Contém apenas os atributos que rules.py precisa:
      player, row, col, is_king, alive
    """
    __slots__ = ('player', 'row', 'col', 'is_king', 'alive')

    def __init__(self, player: int, row: int, col: int,
                 is_king: bool, alive: bool):
        self.player  = player
        self.row     = row
        self.col     = col
        self.is_king = is_king
        self.alive   = alive


def _copy_pieces(pieces) -> list:
    """Cria cópias leves (_P) de uma lista de peças — muito mais rápido que deepcopy."""
    return [_P(p.player, p.row, p.col, p.is_king, p.alive) for p in pieces]


# ------------------------------------------------------------------ #
#  IA principal                                                        #
# ------------------------------------------------------------------ #

class AIPlayer:
    """
    Inteligência artificial baseada em Minimax + Alpha-Beta Pruning.
    A IA maximiza o score para o jogador que controla e minimiza para o adversário.
    """

    def __init__(self, depth: int = 3):
        self.depth = depth

    def choose_move(self, pieces: list, ai_player: int) -> "Move | None":
        """
        Escolhe o melhor lance para 'ai_player' dado o estado atual de 'pieces'.
        Retorna None se não houver movimentos disponíveis.

        IMPORTANTE: 'pieces' deve ser uma lista de objetos Piece VIVOS (não _P),
        para que move.captures contenha referências reais e apply_move funcione.
        """
        legal = get_legal_moves(pieces, ai_player)
        if not legal:
            return None

        best_move  = None
        best_score = float('-inf')
        alpha      = float('-inf')
        beta       = float('inf')

        for move in legal:
            # A partir do segundo nível usa-se _P (cópia leve)
            new_pieces = self._apply_move_copy(pieces, move)
            score = self._minimax(new_pieces, self.depth - 1, False,
                                  ai_player, alpha, beta)
            if score > best_score:
                best_score = score
                best_move  = move
            alpha = max(alpha, score)

        return best_move

    # ------------------------------------------------------------------ #

    def _minimax(self, pieces: list, depth: int, is_maximizing: bool,
                 ai_player: int, alpha: float, beta: float) -> float:
        """Minimax recursivo com Alpha-Beta."""
        human_player = PLAYER2 if ai_player == PLAYER1 else PLAYER1
        current      = ai_player if is_maximizing else human_player

        legal = get_legal_moves(pieces, current)

        # CORREÇÃO: sem movimentos = derrota para o jogador atual.
        # is_maximizing=True  → vez da IA      → sem movimentos → IA perde    → -inf
        # is_maximizing=False → vez do humano  → sem movimentos → humano perde → +inf
        if not legal:
            return float('-inf') if is_maximizing else float('inf')

        if depth == 0:
            return self._evaluate(pieces, ai_player)

        if is_maximizing:
            max_eval = float('-inf')
            for move in legal:
                child    = self._apply_move_copy(pieces, move)
                val      = self._minimax(child, depth - 1, False, ai_player, alpha, beta)
                max_eval = max(max_eval, val)
                alpha    = max(alpha, val)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in legal:
                child    = self._apply_move_copy(pieces, move)
                val      = self._minimax(child, depth - 1, True, ai_player, alpha, beta)
                min_eval = min(min_eval, val)
                beta     = min(beta, val)
                if beta <= alpha:
                    break
            return min_eval

    # ------------------------------------------------------------------ #

    def _evaluate(self, pieces: list, ai_player: int) -> float:
        """Heurística: dama vale 2×, pedra vale 1×."""
        score = 0.0
        for p in pieces:
            if not p.alive:
                continue
            value = 2.0 if p.is_king else 1.0
            if p.player == ai_player:
                score += value
            else:
                score -= value
        return score

    def _apply_move_copy(self, pieces: list, move: "Move") -> list:
        """
        Retorna uma cópia leve (_P) de 'pieces' com o lance aplicado.
        Usa _P em vez de deepcopy — ordens de grandeza mais rápido.
        """
        new_pieces = _copy_pieces(pieces)

        piece = next(
            (p for p in new_pieces
             if p.alive and p.row == move.start[0] and p.col == move.start[1]),
            None
        )
        if piece is None:
            return new_pieces

        piece.row = move.end[0]
        piece.col = move.end[1]

        captured_coords = {(cap.row, cap.col) for cap in move.captures}
        for p in new_pieces:
            if p is not piece and (p.row, p.col) in captured_coords \
                    and p.player != piece.player:
                p.alive = False

        if not piece.is_king:
            if piece.player == PLAYER1 and piece.row == 0:
                piece.is_king = True
            elif piece.player == PLAYER2 and piece.row == BOARD_SIZE - 1:
                piece.is_king = True

        return new_pieces
