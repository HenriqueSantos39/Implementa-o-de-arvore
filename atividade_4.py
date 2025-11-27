"""
atividade_4.py

Implementa uma árvore AVL em Python com:
- Inserção que rebalanceia (rotações simples e duplas)
- Cálculo do fator de balanceamento
- Visualização em ASCII para acompanhar rotações
- Demonstração com sequências fixas (forçando rotações simples e duplas)
- Demonstração com 20 números aleatórios

Como usar: executar `python atividade_4.py`.
"""

import random
import sys
from typing import Optional, List, Tuple


class Node:
    def __init__(self, key: int):
        self.key: int = key
        self.left: Optional['Node'] = None
        self.right: Optional['Node'] = None
        self.height: int = 1  # altura do nó (nó folha = 1)

    def __repr__(self) -> str:
        return f"Node({self.key}, h={self.height})"


class AVLTree:
    def __init__(self):
        self.root: Optional[Node] = None

    # --- utilitários de altura e balanceamento ---
    def _height(self, node: Optional[Node]) -> int:
        return node.height if node else 0

    def _update_height(self, node: Node) -> None:
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _get_balance(self, node: Optional[Node]) -> int:
        if not node:
            return 0
        return self._height(node.left) - self._height(node.right)

    # Exposto: retorna fator de balanceamento de um nó (útil para debugging)
    def balance_factor(self, key: int) -> Optional[int]:
        node = self._find(self.root, key)
        if not node:
            return None
        return self._get_balance(node)

    def _find(self, node: Optional[Node], key: int) -> Optional[Node]:
        if not node:
            return None
        if key == node.key:
            return node
        if key < node.key:
            return self._find(node.left, key)
        else:
            return self._find(node.right, key)

    # --- rotações ---
    def _right_rotate(self, y: Node) -> Node:
        x = y.left
        if x is None:
            return y  # não deveria acontecer em uso correto
        T2 = x.right

        # Rotação
        x.right = y
        y.left = T2

        # Atualiza alturas
        self._update_height(y)
        self._update_height(x)

        return x

    def _left_rotate(self, x: Node) -> Node:
        y = x.right
        if y is None:
            return x
        T2 = y.left

        # Rotação
        y.left = x
        x.right = T2

        # Atualiza alturas
        self._update_height(x)
        self._update_height(y)

        return y

    # --- inserção pública ---
    def insert(self, key: int) -> None:
        self.root = self._insert(self.root, key)

    def _insert(self, node: Optional[Node], key: int) -> Node:
        # Inserção padrão em BST
        if node is None:
            return Node(key)
        if key < node.key:
            node.left = self._insert(node.left, key)
        elif key > node.key:
            node.right = self._insert(node.right, key)
        else:
            # não permitimos chaves duplicadas nesta implementação
            return node

        # Atualiza a altura do ancestral
        self._update_height(node)

        # Checa fator de balanceamento
        balance = self._get_balance(node)

        # Casos de rotação
        # Left Left
        if balance > 1 and key < node.left.key:
            return self._right_rotate(node)

        # Right Right
        if balance < -1 and key > node.right.key:
            return self._left_rotate(node)

        # Left Right
        if balance > 1 and key > node.left.key:
            node.left = self._left_rotate(node.left)
            return self._right_rotate(node)

        # Right Left
        if balance < -1 and key < node.right.key:
            node.right = self._right_rotate(node.right)
            return self._left_rotate(node)

        return node

    # --- verificações e utilitários ---
    def is_bst_util(self, node: Optional[Node], low: int, high: int) -> bool:
        if not node:
            return True
        if not (low < node.key < high):
            return False
        return self.is_bst_util(node.left, low, node.key) and self.is_bst_util(node.right, node.key, high)

    def is_avl(self, node: Optional[Node] = None) -> bool:
        if node is None:
            node = self.root
        if node is None:
            return True
        left_ok = self.is_avl(node.left)
        right_ok = self.is_avl(node.right)
        balanced = abs(self._get_balance(node)) <= 1
        return left_ok and right_ok and balanced

    def get_height(self) -> int:
        return self._height(self.root)

    # --- visualização em ASCII (rotacionada 90 graus anti-horário) ---
    def _print_tree(self, node: Optional[Node], prefix: str = "", is_left: bool = True) -> None:
        if node is None:
            return
        # imprime o ramo direito primeiro (aparece no topo)
        self._print_tree(node.right, prefix + ("│   " if is_left else "    "), False)
        # imprime este nó
        print(prefix + ("└── " if is_left else "┌── ") + f"{node.key} (h={node.height}, bf={self._get_balance(node)})")
        # imprime o ramo esquerdo
        self._print_tree(node.left, prefix + ("    " if is_left else "│   "), True)

    def visualize(self) -> None:
        if not self.root:
            print("<árvore vazia>")
            return
        self._print_tree(self.root)


# --- funções de demonstração solicitadas ---

def demo_fixed_sequences():
    print("DEMONSTRAÇÃO: sequência que força rotação simples (Right Rotation on imbalance) [10, 20, 30]")
    avl = AVLTree()
    seq1 = [10, 20, 30]
    for i, v in enumerate(seq1, 1):
        print(f"\nInserindo {v} (passo {i})...")
        avl.insert(v)
        avl.visualize()
        print(f"Altura atual: {avl.get_height()}\n")

    print("\nDEMONSTRAÇÃO: sequência que força rotação dupla (Left-Right ou Right-Left) [10, 30, 20]")
    avl2 = AVLTree()
    seq2 = [10, 30, 20]
    for i, v in enumerate(seq2, 1):
        print(f"\nInserindo {v} (passo {i})...")
        avl2.insert(v)
        avl2.visualize()
        print(f"Altura atual: {avl2.get_height()}\n")


def demo_random_sequence(count: int = 20, seed: Optional[int] = None):
    if seed is not None:
        random.seed(seed)
    nums: List[int] = []
    # garantimos números distintos para facilitar a BST (evitar duplicatas)
    while len(nums) < count:
        n = random.randint(0, 99)
        if n not in nums:
            nums.append(n)

    print(f"DEMONSTRAÇÃO: inserindo {count} números aleatórios: {nums}\n")
    avl = AVLTree()
    for v in nums:
        avl.insert(v)

    print("Árvore final:")
    avl.visualize()
    print(f"Altura final: {avl.get_height()}")
    print(f"Validação AVL (BST + balance): {avl.is_bst_util(avl.root, -sys.maxsize, sys.maxsize) and avl.is_avl()}")

def main():
    print("=== Atividade 4: Árvore AVL ===\n")

    # Demonstrações fixas
    demo_fixed_sequences()

    # Demonstração com valores aleatórios (seed opcional para reprodutibilidade)
    print("\n=== Demonstração com 20 valores aleatórios ===\n")
    demo_random_sequence(count=20, seed=42)


if __name__ == "__main__":
    main()
