import threading
import pygame as pg
from src.scenes import BaseScene
from src.board import Board
from src.piece import Piece
from src.rules import get_legal_moves, get_moves_for_piece
from settings import (
    BOARD_SIZE, PLAYER1, PLAYER2,
    C_BG, C_TEXT_DARK, SCREEN_WIDTH, SCREEN_HEIGHT
)


class SceneGameplay(BaseScene):

    def __init__(self, game, mode="cpu", player_color=1, first_player=1):
        """
        Parâmetros:
          mode          : "cpu" ou "pvp"
          player_color  : qual cor o JOGADOR humano controla no modo cpu (1 ou 2)
          first_player  : qual jogador começa (PLAYER1 ou PLAYER2)
        """
        super().__init__(game)
        self.mode           = mode
        self.player_color   = player_color
        self.current_player = first_player

        self.board  = Board()
        self.pieces = []
        self._setup_pieces()

        self.selected_piece = None
        self.legal_moves    = []
        self.piece_moves    = []
        self.move_hints     = []
        self.capture_hints  = []

        # Contadores de empate
        self.king_only_moves    = 0
        self.draw_endgame_moves = 0
        self.last_stone_move    = 0
        self.total_moves        = 0

        self.game_over = False
        self.winner    = None
        self.is_draw   = False

        # ── IA em thread separada ──────────────────────────────────── #
        # _ai_thinking : True enquanto a thread está calculando
        # _ai_pending  : Move escolhido pela IA, aguardando aplicação
        # _ai_lock     : protege _ai_pending contra race condition
        # _ai_error    : armazena mensagem se a thread falhou
        self._ai_thinking = False
        self._ai_pending  = None
        self._ai_error    = None
        self._ai_lock     = threading.Lock()

        self._update_legal_moves()

    # ------------------------------------------------------------------ #
    #  Configuração Inicial                                                #
    # ------------------------------------------------------------------ #

    def _setup_pieces(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if (row + col) % 2 == 1:
                    if row < 3:
                        p = Piece(PLAYER2, row, col)
                        p.snap_to(self.board, row, col)
                        self.pieces.append(p)
                    elif row > 4:
                        p = Piece(PLAYER1, row, col)
                        p.snap_to(self.board, row, col)
                        self.pieces.append(p)

    # ------------------------------------------------------------------ #
    #  Eventos                                                             #
    # ------------------------------------------------------------------ #

    def handle_events(self, events):
        if self.game_over:
            self._handle_game_over_events(events)
            return

        for event in events:
            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                from src.scenes.menu import SceneMenu
                self.game.change_scene(SceneMenu(self.game))
                return

            # Bloqueia cliques enquanto for turno da IA ou ela estiver calculando
            if self.mode == "cpu" and self.current_player != self.player_color:
                continue
            if self._ai_thinking:
                continue

            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                pos = self.board.screen_to_grid(*event.pos)
                if pos:
                    self._handle_click(pos)

    def _handle_click(self, pos: tuple):
        row, col = pos

        if self.selected_piece:
            chosen = self._find_move(row, col)
            if chosen:
                self._execute_move(chosen)
                return
            if not self._try_select(row, col):
                self.selected_piece = None
                self.move_hints     = []
                self.capture_hints  = []
        else:
            self._try_select(row, col)

    def _try_select(self, row, col) -> bool:
        piece = self._get_piece_at(row, col)
        if piece and piece.player == self.current_player:
            moves = get_moves_for_piece(piece, self.pieces)
            if moves:
                self.selected_piece = piece
                self.piece_moves    = moves
                self._compute_hints(moves)
                return True
        return False

    def _find_move(self, row, col):
        for m in self.piece_moves:
            if m.end == (row, col):
                return m
        return None

    def _execute_move(self, move):
        self.apply_move(move)

    # ------------------------------------------------------------------ #
    #  Aplicação do Lance                                                  #
    # ------------------------------------------------------------------ #

    def apply_move(self, move):
        piece = self._get_piece_at(*move.start)
        if not piece:
            return

        piece.move_to(self.board, move.end[0], move.end[1], animate=True)

        # move.captures DEVE conter referências a Piece vivos (não _P)
        for captured in move.captures:
            captured.alive = False

        self._check_promotion(piece)
        self._update_draw_counters(piece, move)

        winner = self._check_winner()
        if winner is not None:
            self.game_over = True
            self.winner    = winner
            return

        if self._check_draw():
            self.game_over = True
            self.is_draw   = True
            return

        self.current_player = PLAYER2 if self.current_player == PLAYER1 else PLAYER1
        self.selected_piece = None
        self.piece_moves    = []
        self.move_hints     = []
        self.capture_hints  = []
        self._update_legal_moves()

    def _check_promotion(self, piece: Piece):
        if piece.is_king:
            return
        if piece.player == PLAYER1 and piece.row == 0:
            piece.promote()
        elif piece.player == PLAYER2 and piece.row == BOARD_SIZE - 1:
            piece.promote()

    # ------------------------------------------------------------------ #
    #  Verificações de Fim de Jogo                                         #
    # ------------------------------------------------------------------ #

    def _check_winner(self):
        p1_alive = any(p.player == PLAYER1 and p.alive for p in self.pieces)
        p2_alive = any(p.player == PLAYER2 and p.alive for p in self.pieces)

        if not p1_alive:
            return PLAYER2
        if not p2_alive:
            return PLAYER1

        next_player = PLAYER2 if self.current_player == PLAYER1 else PLAYER1
        if not get_legal_moves(self.pieces, next_player):
            return self.current_player

        return None

    def _check_draw(self) -> bool:
        if self.king_only_moves >= 20:
            return True
        if self._is_endgame_scenario() and self.draw_endgame_moves >= 5:
            return True
        return False

    def _is_endgame_scenario(self) -> bool:
        p1_pieces = [p for p in self.pieces if p.player == PLAYER1 and p.alive]
        p2_pieces = [p for p in self.pieces if p.player == PLAYER2 and p.alive]
        p1_kings  = sum(1 for p in p1_pieces if p.is_king)
        p2_kings  = sum(1 for p in p2_pieces if p.is_king)
        p1_stones = len(p1_pieces) - p1_kings
        p2_stones = len(p2_pieces) - p2_kings

        if len(p1_pieces) + len(p2_pieces) > 5:
            return False

        scenarios = [
            (2, 0, 2, 0),
            (2, 0, 1, 0),
            (2, 0, 1, 1),
            (1, 0, 1, 0),
            (1, 0, 1, 1),
        ]
        state = (p1_kings, p1_stones, p2_kings, p2_stones)
        rev   = (p2_kings, p2_stones, p1_kings, p1_stones)
        return state in scenarios or rev in scenarios

    def _update_draw_counters(self, piece: Piece, move):
        self.total_moves += 1

        if move.is_capture or not piece.is_king:
            self.king_only_moves = 0
        else:
            self.king_only_moves += 1

        if self._is_endgame_scenario():
            self.draw_endgame_moves += 1
        else:
            self.draw_endgame_moves = 0

    # ------------------------------------------------------------------ #
    #  IA em thread separada                                               #
    # ------------------------------------------------------------------ #

    def _start_ai_thread(self):
        """Dispara a thread da IA. Não faz nada se já estiver calculando."""
        if self._ai_thinking:
            return

        self._ai_error    = None
        self._ai_thinking = True
        t = threading.Thread(target=self._run_ai, daemon=True)
        t.start()

    def _run_ai(self):
        """
        Executado na thread da IA.

        BUG CORRIGIDO: o bloco try/except garante que _ai_thinking seja
        sempre resetado para False, mesmo se ocorrer qualquer exceção
        interna (AttributeError, RecursionError, etc.). Sem isso, uma
        exceção silenciosa deixava _ai_thinking=True para sempre e o
        jogo travava permanentemente.

        BUG CORRIGIDO: choose_move é chamado com self.pieces (Piece vivos),
        não com uma cópia _P. Isso garante que move.captures contenha
        referências reais às Piece, para que apply_move possa marcar
        captured.alive = False no objeto correto.
        """
        best_move = None
        try:
            from src.ai import AIPlayer

            # Captura current_player antes do cálculo (thread safety)
            current_player = self.current_player

            ai = AIPlayer(depth=3)

            # Passa self.pieces DIRETAMENTE para que os Move retornados
            # tenham .captures com referências a Piece vivos.
            best_move = ai.choose_move(self.pieces, current_player)

        except Exception as exc:
            # Registra o erro mas não deixa o jogo travar
            self._ai_error = str(exc)
            best_move = None

        finally:
            # SEMPRE libera o estado, com ou sem exceção
            with self._ai_lock:
                self._ai_pending  = best_move
                self._ai_thinking = False

    # ------------------------------------------------------------------ #
    #  Utilidades                                                          #
    # ------------------------------------------------------------------ #

    def _get_piece_at(self, row, col):
        for p in self.pieces:
            if p.alive and p.row == row and p.col == col:
                return p
        return None

    def _update_legal_moves(self):
        self.legal_moves = get_legal_moves(self.pieces, self.current_player)

    def _compute_hints(self, moves):
        self.move_hints    = []
        self.capture_hints = []
        for m in moves:
            if m.is_capture:
                self.capture_hints.append(m.end)
            else:
                self.move_hints.append(m.end)

    def _handle_game_over_events(self, events):
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key in (pg.K_RETURN, pg.K_ESCAPE):
                    from src.scenes.menu import SceneMenu
                    self.game.change_scene(SceneMenu(self.game))

    # ------------------------------------------------------------------ #
    #  Atualização                                                         #
    # ------------------------------------------------------------------ #

    def update(self, dt):
        for piece in self.pieces:
            piece.update(dt)

        if self.game_over:
            return

        is_ai_turn = (self.mode == "cpu" and
                      self.current_player != self.player_color)

        if not is_ai_turn:
            return

        # ── Passo 1: iniciar thread quando pronta ──────────────────── #
        # Só começa quando: não está pensando, não tem resultado pendente
        # e nenhuma animação está em curso (espera a peça chegar ao destino).
        if not self._ai_thinking and self._ai_pending is None:
            if not any(p.is_moving for p in self.pieces):
                self._start_ai_thread()
            return   # aguarda: não aplica nada neste frame

        # ── Passo 2: aplicar resultado quando disponível ───────────── #
        # Lê _ai_pending sob lock para evitar race condition com a thread.
        with self._ai_lock:
            pending = self._ai_pending

        # Aplica apenas quando a animação anterior terminou
        if pending is not None and not any(p.is_moving for p in self.pieces):
            with self._ai_lock:
                self._ai_pending = None
            self.apply_move(pending)

    # ------------------------------------------------------------------ #
    #  Renderização                                                         #
    # ------------------------------------------------------------------ #

    def draw(self, screen: pg.Surface):
        screen.fill(C_BG)

        selected_pos = (self.selected_piece.row, self.selected_piece.col) \
            if self.selected_piece else None

        self.board.draw(
            screen,
            move_hints=self.move_hints,
            capture_hints=self.capture_hints,
            selected_pos=selected_pos
        )

        for piece in self.pieces:
            if piece.alive:
                piece.draw(screen)

        self._draw_hud(screen)

        if self.game_over:
            self._draw_game_over(screen)

    def _draw_hud(self, screen):
        player_name = "Jogador 1" if self.current_player == PLAYER1 else \
                      ("CPU" if self.mode == "cpu" else "Jogador 2")

        if self._ai_thinking:
            player_name += "  (pensando...)"
        elif self._ai_error:
            player_name += "  [erro IA]"

        text = f"Vez de: {player_name}   |   Lances: {self.total_moves}"
        surf = self.game.font_small.render(text, True, C_TEXT_DARK)
        screen.blit(surf, (20, 10))

        p1_count = sum(1 for p in self.pieces if p.player == PLAYER1 and p.alive)
        p2_count = sum(1 for p in self.pieces if p.player == PLAYER2 and p.alive)
        count_text = f"J1: {p1_count} peças   J2: {p2_count} peças"
        c_surf = self.game.font_small.render(count_text, True, C_TEXT_DARK)
        screen.blit(c_surf, (20, 35))

        esc_surf = self.game.font_small.render("ESC = Menu", True, (150, 140, 130))
        screen.blit(esc_surf, (SCREEN_WIDTH - 130, 10))

    def _draw_game_over(self, screen):
        overlay = pg.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        if self.is_draw:
            msg = "EMPATE!"
        else:
            name = "Jogador 1" if self.winner == PLAYER1 else \
                   ("CPU" if self.mode == "cpu" else "Jogador 2")
            msg = f"{name} VENCEU!"

        t = self.game.font_title.render(msg, True, (255, 230, 50))
        screen.blit(t, t.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40)))

        sub = self.game.font_menu.render("ENTER = Menu Principal", True, (240, 240, 240))
        screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)))
