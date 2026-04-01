from dataclasses import dataclass, field

@dataclass
class Move:
    """
    Representa um lance completo, que pode envolver
    uma sequência de capturas encadeadas.

    Atributos:
      start       : (row, col) posição de origem
      end         : (row, col) posição final
      path        : lista de posições intermediárias [(r,c), ...]
                    (relevante em capturas múltiplas)
      captures    : lista de peças capturadas ao longo do lance
      is_capture  : True se este lance captura pelo menos uma peça
    """
    start:      tuple
    end:        tuple
    path:       list = field(default_factory=list)
    captures:   list = field(default_factory=list)  # lista de objetos Piece

    @property
    def is_capture(self):
        return len(self.captures) > 0

    def capture_count(self):
        return len(self.captures)