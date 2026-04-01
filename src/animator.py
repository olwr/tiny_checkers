"""
Sistema de animação por spritesheet para os lanceiros do Tiny Checkers.

Especificação dos spritesheets:
  Lanceiro  : frames 320×320 px, dispostos lado a lado na horizontal
  King_Effect: frames 192×192 px, dispostos lado a lado na horizontal

Caminho dos assets (relativo ao main.py):
  assets/sprites/Light units/Lancer/*.png
  assets/sprites/Dark units/Lancer/*.png
  assets/sprites/King_Effect.png
"""
import os
import pygame as pg

# ── Geometria dos spritesheets ────────────────────────────────────────────────
_LANCER_FW  = 320   # largura de um frame de lanceiro (px)
_LANCER_FH  = 320   # altura de um frame de lanceiro (px)
_KING_FW    = 192   # largura de um frame de King_Effect (px)
_KING_FH    = 192   # altura de um frame de King_Effect (px)

# ── Tamanho de exibição na tela ───────────────────────────────────────────────
LANCER_DISP = 72    # lanceiro renderizado em 72×72 px (cabe no tile 80 px c/ margem)
KING_DISP   = 38    # king effect overlay em 38×38 px

# ── Velocidades das animações (ms por frame) ──────────────────────────────────
_MS_IDLE    = 120
_MS_RUN     = 75
_MS_ATTACK  = 100
_MS_DEFENCE = 100
_MS_KING    = 100

# ─────────────────────────────────────────────────────────────────────────────
class _AnimClip:
    """Um clipe de animação: frames já redimensionados, normal e espelhado."""

    __slots__ = ("normal", "flipped", "ms_per_frame", "loop", "count")

    def __init__(self, normal: list, flipped: list,
                 ms_per_frame: int, loop: bool):
        self.normal       = normal    # list[pg.Surface]
        self.flipped      = flipped   # list[pg.Surface] – espelho horizontal
        self.ms_per_frame = ms_per_frame
        self.loop         = loop
        self.count        = len(normal)

def _load_clip(path: str, frame_w: int, frame_h: int,
               disp_w: int, disp_h: int,
               ms: int, loop: bool) -> "_AnimClip | None":
    """
    Carrega um spritesheet, fatiaa em frames e pré-redimensiona para exibição.
    Retorna None silenciosamente se o arquivo não existir.
    """
    if not os.path.exists(path):
        return None
    try:
        sheet = pg.image.load(path).convert_alpha()
    except Exception:
        return None

    n_frames = sheet.get_width() // frame_w
    normal, flipped = [], []
    for i in range(n_frames):
        raw    = sheet.subsurface((i * frame_w, 0, frame_w, frame_h))
        scaled = pg.transform.smoothscale(raw, (disp_w, disp_h))
        normal.append(scaled)
        flipped.append(pg.transform.flip(scaled, True, False))

    return _AnimClip(normal, flipped, ms, loop)

# ─────────────────────────────────────────────────────────────────────────────
class SpriteAnimator:
    """
    Controlador de animação para um único lanceiro.

    Estados:
      IDLE   – toca Lancer_Idle em loop (estado padrão)
      MOVING – toca Lancer_Run em loop enquanto a animação de pixels roda;
               reverte automaticamente para IDLE ao fim do deslizamento
    """
    IDLE   = "idle"
    MOVING = "moving"

    def __init__(self, player: int):
        from settings import PLAYER1
        folder     = "Light units" if player == PLAYER1 else "Dark units"
        lancer_dir = os.path.join("assets", "sprites", folder, "Lancer")
        king_path  = os.path.join("assets", "sprites", "King_Effect.png")

        # ── helper ──────────────────────────────────────────────────
        def lancer_clip(fname: str, ms: int, loop: bool = True):
            return _load_clip(
                os.path.join(lancer_dir, fname),
                _LANCER_FW, _LANCER_FH,
                LANCER_DISP, LANCER_DISP,
                ms, loop
            )

        # ── carregar todos os clipes ─────────────────────────────────
        self._clips: dict[str, "_AnimClip | None"] = {
            # Estados usados pelo jogo
            "idle": lancer_clip("Lancer_Idle.png",             _MS_IDLE,    True),
            "run":  lancer_clip("Lancer_Run.png",              _MS_RUN,     True),
            # Ataques (disparo único, 3 frames)
            "up_atk":        lancer_clip("Lancer_Up_Attack.png",        _MS_ATTACK,  False),
            "upright_atk":   lancer_clip("Lancer_UpRight_Attack.png",   _MS_ATTACK,  False),
            "down_atk":      lancer_clip("Lancer_Down_Attack.png",      _MS_ATTACK,  False),
            "downright_atk": lancer_clip("Lancer_DownRight_Attack.png", _MS_ATTACK,  False),
            "right_atk":     lancer_clip("Lancer_Right_Attack.png",     _MS_ATTACK,  False),
            # Defesas (6 frames)
            "up_def":        lancer_clip("Lancer_Up_Defence.png",        _MS_DEFENCE, False),
            "upright_def":   lancer_clip("Lancer_UpRight_Defence.png",   _MS_DEFENCE, False),
            "down_def":      lancer_clip("Lancer_Down_Defence.png",      _MS_DEFENCE, False),
            "downright_def": lancer_clip("Lancer_DownRight_Defence.png", _MS_DEFENCE, False),
            "right_def":     lancer_clip("Lancer_Right_Defence.png",     _MS_DEFENCE, False),
        }

        self._king_clip = _load_clip(
            king_path, _KING_FW, _KING_FH,
            KING_DISP, KING_DISP,
            _MS_KING, True
        )

        # True se pelo menos o clipe de idle foi carregado com sucesso
        self.has_sprites: bool = self._clips.get("idle") is not None

        # ── estado de reprodução ─────────────────────────────────────
        self._state   : str   = self.IDLE
        self._frame   : int   = 0
        self._elapsed : float = 0.0   # ms acumulados no frame atual
        self._flip_h  : bool  = False  # espelhar para movimentos à esquerda

        self._king_frame   : int   = 0
        self._king_elapsed : float = 0.0

    # ── API pública ───────────────────────────────────────────────────────────

    def notify_move_start(self, dr: int, dc: int) -> None:
        """Chamado quando a peça começa a deslizar na tela.
        dr = variação de linha, dc = variação de coluna."""
        self._state   = self.MOVING
        self._frame   = 0
        self._elapsed = 0.0
        # Movimentos à esquerda (dc < 0) espelham a animação
        self._flip_h  = (dc < 0)

    def notify_move_end(self) -> None:
        """Chamado quando o deslizamento de pixels termina."""
        if self._state == self.MOVING:
            self._state   = self.IDLE
            self._frame   = 0
            self._elapsed = 0.0

    def update(self, dt: float, piece_moving: bool) -> None:
        """
        Avança os timers de animação.
        dt           : delta de tempo em milissegundos
        piece_moving : True enquanto a animação de pixel da peça está em curso
        """
        # Transição automática MOVING → IDLE quando o deslizamento acaba
        if self._state == self.MOVING and not piece_moving:
            self.notify_move_end()

        clip = self._active_clip()
        if clip:
            self._elapsed += dt
            while self._elapsed >= clip.ms_per_frame:
                self._elapsed -= clip.ms_per_frame
                if self._frame < clip.count - 1:
                    self._frame += 1
                elif clip.loop:
                    self._frame = 0

        # Efeito de dama – atualiza independentemente
        if self._king_clip:
            self._king_elapsed += dt
            while self._king_elapsed >= self._king_clip.ms_per_frame:
                self._king_elapsed -= self._king_clip.ms_per_frame
                self._king_frame = (self._king_frame + 1) % self._king_clip.count

    def draw(self, screen: pg.Surface, cx: int, cy: int,
             is_king: bool, alpha: int = 255) -> None:
        """
        Renderiza o lanceiro centralizado em (cx, cy).
        alpha: 0-255, usado para efeito de fade (peça morrendo).
        """
        clip = self._active_clip()
        if clip is None:
            return

        frames = clip.flipped if self._flip_h else clip.normal
        frame  = frames[min(self._frame, len(frames) - 1)]

        if alpha < 255:
            frame = frame.copy()
            frame.fill((255, 255, 255, alpha), special_flags=pg.BLEND_RGBA_MULT)

        screen.blit(frame, frame.get_rect(center=(cx, cy)))

        # Efeito de dama – flutua acima do centro da peça
        if is_king and self._king_clip:
            kf = self._king_clip.normal[self._king_frame]
            if alpha < 255:
                kf = kf.copy()
                kf.fill((255, 255, 255, alpha), special_flags=pg.BLEND_RGBA_MULT)
            screen.blit(kf, kf.get_rect(center=(cx, cy - LANCER_DISP // 3)))

    # ── Interno ───────────────────────────────────────────────────────────────

    def _active_clip(self) -> "_AnimClip | None":
        if self._state == self.MOVING:
            return self._clips.get("run") or self._clips.get("idle")
        return self._clips.get("idle")
