# modelos.py
# ==============================================================================
# CAMADA DE MODELO / REGRAS DE NEGÓCIO (POO)
# ==============================================================================
# Conceitos para Apresentação ao Docente:
# 1. Herança e Polimorfismo: Classe base ItemBazar com especializações
#    (Roupa, Artesanato e ProdutoGeral).
# 2. Encapsulamento de Comportamento: Cada classe é responsável por calcular
#    seu próprio preço final.
# ==============================================================================

class Usuario:
    """Representa o usuário autenticado na sessão atual."""
    def __init__(self, id_user: int, usuario: str, nome: str, cargo: str = "Vendedor"):
        self.id = id_user
        self.usuario = usuario
        self.nome = nome
        self.cargo = cargo

    def e_admin(self) -> bool:
        return self.cargo.lower() == "admin"


class ItemBazar:
    """Superclasse genérica de itens do bazar."""
    def __init__(self, nome: str, preco_base: float, categoria: str, tipo: str = "Geral", id_item: int = None, status: str = "Disponível"):
        self.id = id_item
        self.nome = nome
        self.preco_base = preco_base
        self.categoria = categoria
        self.tipo = tipo
        self.status = status

    def calcular_preco_final(self) -> float:
        return self.preco_base

    def __str__(self):
        return f"[{self.tipo}] {self.nome} - R$ {self.calcular_preco_final():.2f}"


class Roupa(ItemBazar):
    """Subclasse Roupa com regra de desconto para itens usados (Polimorfismo)."""
    def __init__(self, nome: str, preco_base: float, categoria: str, tamanho: str, conservacao: str, id_item: int = None, status: str = "Disponível", desconto_percentual: float = 20.0):
        super().__init__(nome, preco_base, categoria, tipo="Vestuário", id_item=id_item, status=status)
        self.tamanho = tamanho
        self.conservacao = conservacao
        self.desconto_percentual = desconto_percentual

    def calcular_preco_final(self) -> float:
        if "Usado" in self.conservacao:
            return self.preco_base * (1 - self.desconto_percentual / 100)
        return self.preco_base

    def __str__(self):
        return f"[Roupa {self.tamanho}] {self.nome} ({self.conservacao})"


class Artesanato(ItemBazar):
    """Subclasse para itens de artesanato e doações."""
    def __init__(self, nome: str, preco_base: float, categoria: str, doador: str, id_item: int = None, status: str = "Disponível"):
        super().__init__(nome, preco_base, categoria, tipo="Artesanato", id_item=id_item, status=status)
        self.doador = doador

    def calcular_preco_final(self) -> float:
        return self.preco_base

    def __str__(self):
        return f"[Artesanato] {self.nome} (Doador: {self.doador})"


class ProdutoGeral(ItemBazar):
    """
    Subclasse para a categoria 'Outros Produtos'.
    Explicação para o Docente:
    Permite instanciar itens de categorias customizadas informadas pelo usuário.
    """
    def __init__(self, nome: str, preco_base: float, tipo_customizado: str, id_item: int = None, status: str = "Disponível"):
        super().__init__(nome, preco_base, categoria=tipo_customizado, tipo=tipo_customizado, id_item=id_item, status=status)

    def calcular_preco_final(self) -> float:
        return self.preco_base

    def __str__(self):
        return f"[{self.tipo}] {self.nome}"