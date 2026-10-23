# app.py
# ==============================================================================
# CAMADA DE INTERFACE GRÁFICA / CONTROLE (CustomTkinter)
# ==============================================================================
# Explicação Didática / Tópicos para Apresentação:
# 1. Modularização: Separação das regras de negócio (modelos.py) e persistência
#    de dados (banco.py) da interface visual (app.py).
# 2. Design Pattern (Observer/Reatividade): O dashboard reage em tempo real às
#    alterações de vendas e edição de metas financeiras.
# 3. Tratamento de Exceções e UX: Validações de entradas numéricas, quebra de
#    linha automática (wraplength) e controle modal para telas de checkout.
# ==============================================================================

import os
import customtkinter as ctk
from tkinter import messagebox, filedialog, simpledialog
from PIL import Image
from modelos import Roupa, Artesanato, ProdutoGeral, Usuario
import banco

# Configuração global de tema da interface
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")
OPCOES_DESCONTO_VENDA = ["Sem desconto"] + [f"{percentual}%" for percentual in range(5, 51, 5)]
CORES_TEMA = {
    "Azul": ("#1F6AA5", "#144870", "white"),
    "Verde": ("#2E8B57", "#21633E", "white"),
    "Laranja": ("#D97706", "#A95705", "white"),
    "Bege": ("#E8D9B5", "#CDB98D", "#302A20")
}


class TelaLogin(ctk.CTkFrame):
    """
    Componente de Autenticação.
    Valida as credenciais do usuário diretamente na base de dados SQLite.
    """
    def __init__(self, master, ao_logar_sucesso):
        super().__init__(master)
        self.ao_logar_sucesso = ao_logar_sucesso
        self.pack(fill="both", expand=True)
        self.construir_login()

    def construir_login(self):
        frame_card = ctk.CTkFrame(self, width=380, height=380, corner_radius=15)
        frame_card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(frame_card, text="🔒 Acesso ao Sistema", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(35, 20))

        ctk.CTkLabel(frame_card, text="Usuário:").pack(anchor="w", padx=35, pady=(5, 0))
        self.entry_user = ctk.CTkEntry(frame_card, width=300, placeholder_text="Digite seu usuário")
        self.entry_user.pack(padx=35, pady=(0, 15))

        ctk.CTkLabel(frame_card, text="Senha:").pack(anchor="w", padx=35, pady=(5, 0))
        self.entry_senha = ctk.CTkEntry(frame_card, show="*", width=300, placeholder_text="Digite sua senha")
        self.entry_senha.pack(padx=35, pady=(0, 20))

        ctk.CTkButton(
            frame_card,
            text="Entrar",
            width=300,
            height=40,
            fg_color="#1F6AA5",
            hover_color="#144870",
            font=ctk.CTkFont(weight="bold"),
            command=self.validar_login
        ).pack(padx=35, pady=10)

    def validar_login(self):
        usuario = self.entry_user.get().strip()
        senha = self.entry_senha.get().strip()

        dados_user = banco.autenticar_usuario(usuario, senha)
        if dados_user:
            user_obj = Usuario(dados_user[0], dados_user[1], dados_user[2], dados_user[3])
            self.pack_forget()
            self.ao_logar_sucesso(user_obj)
        else:
            messagebox.showerror("Erro de Autenticação", "Usuário ou senha incorretos!")


class JanelaConfirmacaoPagamento(ctk.CTkToplevel):
    """
    Janela Modal de Pagamento (Checkout).
    Aplica lógica para cálculo de parcelas de cartão e troco em dinheiro.
    """
    def __init__(self, parent, total_compra: float, ao_confirmar):
        super().__init__(parent)
        self.title("Confirmação de Pagamento")
        self.geometry("420x450")
        self.grab_set()  # Bloqueia a janela de trás tornando-a modal
        self.resizable(False, False)

        self.total_compra = total_compra
        self.ao_confirmar = ao_confirmar

        ctk.CTkLabel(self, text="💳 Finalizar Pagamento", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(15, 5))
        ctk.CTkLabel(self, text=f"Total a Pagar: R$ {self.total_compra:.2f}", font=ctk.CTkFont(size=18, weight="bold"), text_color="#2EB872").pack(pady=(0, 15))

        ctk.CTkLabel(self, text="Forma de Pagamento:").pack(anchor="w", padx=30, pady=(5, 0))
        self.combo_pagamento = ctk.CTkOptionMenu(
            self,
            values=["PIX", "Dinheiro", "Cartão de Débito", "Cartão de Crédito"],
            command=self.alternar_opcoes_pagamento,
            width=360
        )
        self.combo_pagamento.pack(padx=30, pady=(0, 15))

        # Painel Dinâmico para Cartão de Crédito
        self.frame_credito = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(self.frame_credito, text="Número de Parcelas:").pack(anchor="w", pady=(2, 0))
        
        opcoes_parcelas = [f"{i}x de R$ {(self.total_compra/i):.2f}" for i in range(1, 13)]
        self.combo_parcelas = ctk.CTkOptionMenu(self.frame_credito, values=opcoes_parcelas, width=360, command=self.atualizar_resumo_parcelas)
        self.combo_parcelas.pack(pady=(0, 5))
        
        self.lbl_resumo_parcelas = ctk.CTkLabel(self.frame_credito, text=f"1 parcelas de R$ {self.total_compra:.2f}", font=ctk.CTkFont(weight="bold"))
        self.lbl_resumo_parcelas.pack(pady=5)

        # Painel Dinâmico para Dinheiro / Troco
        self.frame_dinheiro = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(self.frame_dinheiro, text="Valor Entregue pelo Cliente (R$):").pack(anchor="w", pady=(2, 0))
        self.entry_valor_recebido = ctk.CTkEntry(self.frame_dinheiro, placeholder_text="0.00", width=360)
        self.entry_valor_recebido.pack(pady=(0, 5))
        self.entry_valor_recebido.bind("<KeyRelease>", self.calcular_troco)

        self.lbl_troco = ctk.CTkLabel(self.frame_dinheiro, text="Troco: R$ 0.00", font=ctk.CTkFont(size=14, weight="bold"), text_color="#E74C3C")
        self.lbl_troco.pack(pady=5)

        ctk.CTkButton(
            self,
            text="✅ Confirmar e Finalizar Venda",
            fg_color="#2EB872",
            hover_color="#1E804B",
            height=40,
            font=ctk.CTkFont(weight="bold"),
            command=self.processar_confirmacao
        ).pack(side="bottom", pady=20, padx=30, fill="x")

        self.alternar_opcoes_pagamento(self.combo_pagamento.get())

    def alternar_opcoes_pagamento(self, forma_selecionada):
        self.frame_credito.pack_forget()
        self.frame_dinheiro.pack_forget()

        if forma_selecionada == "Cartão de Crédito":
            self.frame_credito.pack(padx=30, fill="x")
            self.atualizar_resumo_parcelas(self.combo_parcelas.get())
        elif forma_selecionada == "Dinheiro":
            self.frame_dinheiro.pack(padx=30, fill="x")

    def atualizar_resumo_parcelas(self, selecao):
        num_parcelas = int(selecao.split("x")[0])
        valor_parc = self.total_compra / num_parcelas
        self.lbl_resumo_parcelas.configure(
            text=f"Pagamento em {num_parcelas}x de R$ {valor_parc:.2f} sem juros"
        )

    def calcular_troco(self, event=None):
        try:
            val_str = self.entry_valor_recebido.get().replace(",", ".").strip()
            val_entregue = float(val_str) if val_str else 0.0
            troco = val_entregue - self.total_compra

            if troco >= 0:
                self.lbl_troco.configure(text=f"Troco: R$ {troco:.2f}", text_color="#2EB872")
            else:
                self.lbl_troco.configure(text=f"Faltam: R$ {abs(troco):.2f}", text_color="#E74C3C")
        except ValueError:
            self.lbl_troco.configure(text="Valor Inválido", text_color="#E74C3C")

    def processar_confirmacao(self):
        forma = self.combo_pagamento.get()
        num_parcelas = 1

        if forma == "Cartão de Crédito":
            num_parcelas = int(self.combo_parcelas.get().split("x")[0])
        elif forma == "Dinheiro":
            try:
                val_str = self.entry_valor_recebido.get().replace(",", ".").strip()
                val_entregue = float(val_str) if val_str else 0.0
                if val_entregue < self.total_compra:
                    messagebox.showerror("Valor Insuficiente", "O valor pago em dinheiro é menor que o total da compra!")
                    return
            except ValueError:
                messagebox.showerror("Erro", "Digite um valor numérico válido para o pagamento em dinheiro.")
                return

        self.destroy()
        self.ao_confirmar(forma, num_parcelas)


class AplicacaoBazar(ctk.CTk):
    """
    Classe Principal da Aplicação.
    Gerencia as abas do sistema, estado do carrinho e sincronização do dashboard.

    Observação didática:
    - Mantém o estado centralizado da aplicação em um único ponto de controle.
    - A criação de helpers para limpar interfaces e calcular valores reduz a
      duplicação de lógica e melhora a coerência entre as telas.
    """
    def __init__(self):
        super().__init__()
        self.title("Sistema de Gestão Comercial - Bazar Beneficente")
        largura_tela = self.winfo_screenwidth()
        altura_tela = self.winfo_screenheight()
        largura_janela = min(1080, max(760, largura_tela - 80))
        altura_janela = min(750, max(500, altura_tela - 100))
        pos_x = max(0, (largura_tela - largura_janela) // 2)
        pos_y = max(0, (altura_tela - altura_janela) // 2)
        self.geometry(f"{largura_janela}x{altura_janela}+{pos_x}+{pos_y}")
        self.minsize(min(760, largura_janela), min(500, altura_janela))

        # Inicialização do Banco de Dados SQLite
        banco.inicializar_banco()

        self.usuario_atual = None
        self.carrinho = []
        self.meta_arrecadacao = 2000.00
        self.caminho_logo_atual = ""
        self.cor_tema = "Azul"

        self.frame_login = TelaLogin(self, self.iniciar_sistema_principal)

    def limpar_container(self, container):
        """Centraliza a limpeza de widgets para manter a UI consistente.

        Esse padrão reduz repetição e evita que uma aba fique com widgets antigos
        após recargas de lista ou alterações no carrinho.
        """
        for child in container.winfo_children():
            child.destroy()

    def obter_total_carrinho(self):
        """Calcula o total do carrinho em um único ponto, preservando a regra de negócio.

        Quando a lógica de cálculo ficava espalhada, o risco de inconsistência era maior.
        """
        return sum(item['valor_final'] for item in self.carrinho)

    def resetar_formulario_produto(self):
        """Padroniza a limpeza dos campos do cadastro.

        Isso melhora a coesão da interface: o formulário sempre é resetado da mesma forma,
        independentemente do tipo de produto cadastrado.
        """
        self.entry_nome.delete(0, "end")
        self.entry_preco.delete(0, "end")
        self.entry_doador.delete(0, "end")
        self.entry_tipo_custom.delete(0, "end")
        self.combo_desconto.set("20%")

    def iniciar_sistema_principal(self, usuario: Usuario):
        self.usuario_atual = usuario

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.montar_sidebar()
        self.montar_painel_principal()

        self.carregar_configuracoes_sistema()
        self.atualizar_dashboard()

    def montar_sidebar(self):
        """Constrói o menu lateral com informações de progresso da meta e usuário."""
        self.sidebar = ctk.CTkScrollableFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.lbl_logo_img = ctk.CTkLabel(self.sidebar, text="")
        self.lbl_logo_img.pack(pady=(20, 5))

        self.lbl_nome_bazar = ctk.CTkLabel(self.sidebar, text="Bazar", font=ctk.CTkFont(size=18, weight="bold"), wraplength=180)
        self.lbl_nome_bazar.pack(pady=(0, 10))

        # Card de acompanhamento de Meta Financeira
        frame_meta_card = ctk.CTkFrame(self.sidebar, fg_color=("gray85", "gray20"))
        frame_meta_card.pack(fill="x", padx=15, pady=10)

        f_meta_head = ctk.CTkFrame(frame_meta_card, fg_color="transparent")
        f_meta_head.pack(fill="x", padx=5, pady=(5, 0))

        ctk.CTkLabel(f_meta_head, text="🎯 Meta Beneficente", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
        
        btn_edit_meta = ctk.CTkButton(f_meta_head, text="✏️", width=25, height=25, fg_color="transparent", hover_color="gray40", command=self.editar_meta_beneficente)
        btn_edit_meta.pack(side="right", padx=5)

        self.lbl_meta_status = ctk.CTkLabel(frame_meta_card, text="R$ 0.00 / R$ 0.00", font=ctk.CTkFont(size=11))
        self.lbl_meta_status.pack(pady=2)

        self.barra_progresso = ctk.CTkProgressBar(frame_meta_card, width=170)
        self.barra_progresso.set(0.0)
        self.barra_progresso.pack(pady=(5, 10))

        ctk.CTkLabel(self.sidebar, text="Aparência / Tema:").pack(anchor="w", padx=15, pady=(10, 2))
        self.switch_tema = ctk.CTkOptionMenu(self.sidebar, values=["Dark", "Light", "System"], command=self.mudar_tema)
        self.switch_tema.pack(padx=15, pady=(0, 15))

        ctk.CTkLabel(
            self.sidebar,
            text="Sistema acompanha o modo claro/escuro do Windows.",
            font=ctk.CTkFont(size=10),
            text_color="gray",
            wraplength=185,
            justify="left"
        ).pack(anchor="w", padx=15, pady=(0, 8))

        ctk.CTkLabel(self.sidebar, text="Cor de destaque:").pack(anchor="w", padx=15, pady=(2, 2))
        self.switch_cor_tema = ctk.CTkOptionMenu(
            self.sidebar,
            values=list(CORES_TEMA),
            command=self.mudar_cor_tema
        )
        self.switch_cor_tema.set(self.cor_tema)
        self.switch_cor_tema.pack(padx=15, pady=(0, 12))

        frame_user_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        frame_user_box.pack(side="bottom", fill="x", padx=15, pady=15)

        lbl_user_info = ctk.CTkLabel(
            frame_user_box,
            text=f"👤 {self.usuario_atual.nome}\n({self.usuario_atual.cargo})",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        lbl_user_info.pack(pady=(0, 8))

        ctk.CTkButton(
            frame_user_box,
            text="🚪 Trocar Usuário / Sair",
            fg_color="#E74C3C",
            hover_color="#C0392B",
            height=32,
            font=ctk.CTkFont(weight="bold"),
            command=self.efetuar_logout
        ).pack(fill="x")

    def efetuar_logout(self):
        if messagebox.askyesno("Confirmar Saída", "Deseja encerrar a sessão e trocar de usuário?"):
            self.sidebar.grid_forget()
            self.main_container.grid_forget()
            self.usuario_atual = None
            self.carrinho.clear()
            self.frame_login = TelaLogin(self, self.iniciar_sistema_principal)

    def editar_meta_beneficente(self):
        """Atualiza a meta financeira no banco de dados e sincroniza o painel visual."""
        novo_valor = simpledialog.askfloat("Editar Meta Beneficente", "Digite o novo valor para a meta (R$):", initialvalue=self.meta_arrecadacao)
        if novo_valor is not None and novo_valor > 0:
            self.meta_arrecadacao = novo_valor
            banco.salvar_configuracoes(self.lbl_nome_bazar.cget("text"), self.caminho_logo_atual, self.meta_arrecadacao)
            self.atualizar_dashboard()

    def montar_painel_principal(self):
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)

        self.tabview = ctk.CTkTabview(self.main_container)
        self.tabview.pack(fill="both", expand=True)

        self.tab_vendas = self.tabview.add("🛒 Caixa")
        self.tab_cadastro = self.tabview.add("📦 Cadastro")
        self.tab_funcionarios = self.tabview.add("👥 Equipe")
        self.tab_historico = self.tabview.add("📊 Histórico")
        self.tab_config = self.tabview.add("⚙️ Ajustes")

        self.montar_aba_vendas()
        self.montar_aba_cadastro()
        self.montar_aba_funcionarios()
        self.montar_aba_historico()
        self.montar_aba_configuracoes()

    def montar_aba_vendas(self):
        self.tab_vendas.grid_columnconfigure(0, weight=1)
        self.tab_vendas.grid_columnconfigure(1, weight=1)
        self.tab_vendas.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self.tab_vendas, text="1. Escolha os Produtos:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        ctk.CTkLabel(self.tab_vendas, text="2. Carrinho de Compras:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=1, sticky="w", padx=10, pady=5)

        self.scroll_produtos = ctk.CTkScrollableFrame(self.tab_vendas)
        self.scroll_produtos.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        self.scroll_carrinho = ctk.CTkScrollableFrame(self.tab_vendas)
        self.scroll_carrinho.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)

        frame_checkout = ctk.CTkFrame(self.tab_vendas)
        frame_checkout.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        ctk.CTkLabel(frame_checkout, text="Comprador:").pack(side="left", padx=(15, 5), pady=10)
        self.entry_comprador = ctk.CTkEntry(frame_checkout, placeholder_text="Ex: Cliente Geral", width=200)
        self.entry_comprador.pack(side="left", padx=5, pady=10)

        self.lbl_total_carrinho = ctk.CTkLabel(frame_checkout, text="Total: R$ 0.00", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_total_carrinho.pack(side="left", padx=20, pady=10)

        ctk.CTkButton(
            frame_checkout,
            text="💳 Ir para Pagamento",
            fg_color="#2EB872",
            hover_color="#1E804B",
            font=ctk.CTkFont(weight="bold"),
            command=self.abrir_checkout_modal
        ).pack(side="right", padx=15, pady=10)

        self.carregar_produtos_venda()

    def adicionar_ao_carrinho(self, produto_dict):
        self.carrinho.append(produto_dict)
        self.atualizar_vista_carrinho()
        self.carregar_produtos_venda()

    def remover_do_carrinho(self, index_item):
        self.carrinho.pop(index_item)
        self.atualizar_vista_carrinho()
        self.carregar_produtos_venda()

    def atualizar_vista_carrinho(self):
        """Recarrega a lista do carrinho usando uma rotina única.

        Essa padronização ajuda a manter a UI consistente quando itens são
        adicionados ou removidos do carrinho.
        """
        self.limpar_container(self.scroll_carrinho)

        total = 0.0
        for idx, item in enumerate(self.carrinho):
            total += item['valor_final']
            f_row = ctk.CTkFrame(self.scroll_carrinho)
            f_row.pack(fill="x", padx=5, pady=2)

            txt = (
                f"{item['nome']}\n"
                f"Preço atual: R$ {item['valor_original']:.2f} | "
                f"Com desconto: R$ {item['valor_final']:.2f}"
            )
            ctk.CTkLabel(f_row, text=txt, wraplength=180, justify="left").pack(
                side="left", padx=10, pady=5, fill="x", expand=True
            )

            combo_desconto = ctk.CTkOptionMenu(
                f_row,
                values=OPCOES_DESCONTO_VENDA,
                width=105,
                command=lambda selecao, i=idx: self.aplicar_desconto_venda(i, selecao)
            )
            combo_desconto.set(
                f"{item['desconto_venda']}%" if item['desconto_venda'] else "Sem desconto"
            )
            combo_desconto.pack(side="right", padx=5, pady=5)

            ctk.CTkButton(
                f_row,
                text="❌",
                width=30,
                fg_color="#E74C3C",
                hover_color="#C0392B",
                command=lambda i=idx: self.remover_do_carrinho(i)
            ).pack(side="right", padx=5, pady=5)

        self.lbl_total_carrinho.configure(text=f"Total: R$ {total:.2f}")
        self.aplicar_cor_tema(self.scroll_carrinho)

    def aplicar_desconto_venda(self, index_item, selecao):
        item = self.carrinho[index_item]
        percentual = 0 if selecao == "Sem desconto" else int(selecao.rstrip("%"))
        item['desconto_venda'] = percentual
        item['valor_final'] = round(item['valor_original'] * (1 - percentual / 100), 2)
        self.atualizar_vista_carrinho()

    def abrir_checkout_modal(self):
        if not self.carrinho:
            messagebox.showwarning("Carrinho Vazio", "Adicione pelo menos um produto ao carrinho para vender.")
            return

        # Reaproveita a regra centralizada de total do carrinho para manter a
        # lógica sempre consistente entre a tela e a confirmação de pagamento.
        total_compra = self.obter_total_carrinho()
        janela = JanelaConfirmacaoPagamento(self, total_compra, self.finalizar_venda_carrinho)
        self.aplicar_cor_tema(janela)

    def finalizar_venda_carrinho(self, forma_pagamento: str, parcelas: int):
        comprador = self.entry_comprador.get().strip() or "Cliente Geral"
        vendedor_id = self.usuario_atual.id

        banco.registrar_venda_multipla_db(self.carrinho, comprador, forma_pagamento, parcelas, vendedor_id)

        msg = f"Venda realizada com sucesso!\n\nItens vendidos: {len(self.carrinho)}\nForma: {forma_pagamento}"
        if forma_pagamento == "Cartão de Crédito":
            msg += f" ({parcelas}x)"
        messagebox.showinfo("Sucesso", msg)

        self.carrinho.clear()
        self.entry_comprador.delete(0, "end")
        self.atualizar_vista_carrinho()
        self.carregar_produtos_venda()
        self.carregar_historico_vendas()
        self.atualizar_dashboard()

    def montar_aba_cadastro(self):
        ctk.CTkLabel(self.tab_cadastro, text="Tipo de Item:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=15, pady=(10, 2))

        self.var_tipo = ctk.StringVar(value="Vestuário")
        frame_radio = ctk.CTkFrame(self.tab_cadastro, fg_color="transparent")
        frame_radio.pack(anchor="w", padx=15, pady=(0, 10))

        ctk.CTkRadioButton(frame_radio, text="Vestuário (Roupa)", variable=self.var_tipo, value="Vestuário", command=self.alternar_campos_tipo).pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(frame_radio, text="Artesanato / Doação", variable=self.var_tipo, value="Artesanato", command=self.alternar_campos_tipo).pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(frame_radio, text="Outros Produtos...", variable=self.var_tipo, value="Outros", command=self.alternar_campos_tipo).pack(side="left")

        ctk.CTkLabel(self.tab_cadastro, text="Nome do Produto:").pack(anchor="w", padx=15, pady=(2, 0))
        self.entry_nome = ctk.CTkEntry(self.tab_cadastro, placeholder_text="Ex: Casaco de Lã", width=400)
        self.entry_nome.pack(anchor="w", padx=15, pady=(0, 8))

        ctk.CTkLabel(self.tab_cadastro, text="Preço Base (R$):").pack(anchor="w", padx=15, pady=(2, 0))
        self.entry_preco = ctk.CTkEntry(self.tab_cadastro, placeholder_text="25.00", width=180)
        self.entry_preco.pack(anchor="w", padx=15, pady=(0, 8))

        self.frame_roupa = ctk.CTkFrame(self.tab_cadastro, fg_color="transparent")
        self.frame_roupa.pack(anchor="w", fill="x", padx=15, pady=0)

        ctk.CTkLabel(self.frame_roupa, text="Tamanho:").pack(anchor="w", pady=(2, 0))
        self.combo_tamanho = ctk.CTkOptionMenu(self.frame_roupa, values=["P", "M", "G", "GG", "Único"], width=120)
        self.combo_tamanho.pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(self.frame_roupa, text="Estado de Conservação:").pack(anchor="w", pady=(2, 0))
        self.combo_conservacao = ctk.CTkOptionMenu(
            self.frame_roupa,
            values=["Usado - Bom Estado", "Novo com Etiqueta"],
            width=220,
            command=self.atualizar_campo_desconto
        )
        self.combo_conservacao.pack(anchor="w", pady=(0, 8))

        self.lbl_desconto = ctk.CTkLabel(self.frame_roupa, text="Desconto para peça usada:")
        self.lbl_desconto.pack(anchor="w", pady=(2, 0))
        self.combo_desconto = ctk.CTkOptionMenu(
            self.frame_roupa,
            values=[f"{percentual}%" for percentual in range(5, 51, 5)],
            width=120
        )
        self.combo_desconto.set("20%")
        self.combo_desconto.pack(anchor="w", pady=(0, 8))

        self.frame_artesanato = ctk.CTkFrame(self.tab_cadastro, fg_color="transparent")
        ctk.CTkLabel(self.frame_artesanato, text="Nome do Doador/Artesão:").pack(anchor="w", pady=(2, 0))
        self.entry_doador = ctk.CTkEntry(self.frame_artesanato, placeholder_text="Ex: Maria Silva", width=300)
        self.entry_doador.pack(anchor="w", pady=(0, 8))

        self.frame_outros = ctk.CTkFrame(self.tab_cadastro, fg_color="transparent")
        ctk.CTkLabel(self.frame_outros, text="Qual é o tipo/categoria deste produto?").pack(anchor="w", pady=(2, 0))
        self.entry_tipo_custom = ctk.CTkEntry(self.frame_outros, placeholder_text="Ex: Livro, Calçado, Brinquedo", width=300)
        self.entry_tipo_custom.pack(anchor="w", pady=(0, 8))

        ctk.CTkButton(
            self.tab_cadastro,
            text="💾 Salvar no Estoque",
            command=self.cadastrar_produto,
            fg_color="#2EB872",
            hover_color="#1E804B",
            height=35,
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 0))

        self.atualizar_campo_desconto(self.combo_conservacao.get())

    def atualizar_campo_desconto(self, conservacao):
        if "Usado" in conservacao:
            self.lbl_desconto.pack(anchor="w", pady=(2, 0))
            self.combo_desconto.pack(anchor="w", pady=(0, 8))
        else:
            self.lbl_desconto.pack_forget()
            self.combo_desconto.pack_forget()

    def alternar_campos_tipo(self):
        self.frame_roupa.pack_forget()
        self.frame_artesanato.pack_forget()
        self.frame_outros.pack_forget()

        opcao = self.var_tipo.get()
        if opcao == "Vestuário":
            self.frame_roupa.pack(anchor="w", fill="x", padx=15, pady=0)
        elif opcao == "Artesanato":
            self.frame_artesanato.pack(anchor="w", fill="x", padx=15, pady=0)
        elif opcao == "Outros":
            self.frame_outros.pack(anchor="w", fill="x", padx=15, pady=0)

    def cadastrar_produto(self):
        """Instancia os objetos aplicando polimorfismo antes da gravação no banco.

        A lógica de criação do objeto mantém a regra de negócio centralizada, e o
        reset do formulário é reutilizado por um helper para evitar duplicação.
        """
        nome = self.entry_nome.get().strip()
        preco_str = self.entry_preco.get().strip().replace(",", ".")

        if not nome or not preco_str:
            messagebox.showwarning("Aviso", "Preencha o nome e o preço base.")
            return

        try:
            preco_base = float(preco_str)
            if preco_base <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Digite um preço válido.")
            return

        opcao = self.var_tipo.get()
        if opcao == "Vestuário":
            novo_item = Roupa(
                nome=nome,
                preco_base=preco_base,
                categoria="Vestuário",
                tamanho=self.combo_tamanho.get(),
                conservacao=self.combo_conservacao.get(),
                desconto_percentual=float(self.combo_desconto.get().replace("%", ""))
            )
        elif opcao == "Artesanato":
            doador = self.entry_doador.get().strip() or "Anônimo"
            novo_item = Artesanato(
                nome=nome,
                preco_base=preco_base,
                categoria="Artesanato",
                doador=doador
            )
        else:
            tipo_cust = self.entry_tipo_custom.get().strip() or "Outros"
            novo_item = ProdutoGeral(
                nome=nome,
                preco_base=preco_base,
                tipo_customizado=tipo_cust
            )

        banco.salvar_produto(novo_item)
        messagebox.showinfo("Sucesso", f"Item '{nome}' cadastrado!")

        self.resetar_formulario_produto()
        self.carregar_produtos_venda()

    def montar_aba_funcionarios(self):
        ctk.CTkLabel(self.tab_funcionarios, text="Cadastrar Novo Funcionário", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))

        f_form = ctk.CTkFrame(self.tab_funcionarios, fg_color="transparent")
        f_form.pack(anchor="w", padx=15, pady=5)

        ctk.CTkLabel(f_form, text="Nome Completo:").grid(row=0, column=0, sticky="w")
        self.entry_func_nome = ctk.CTkEntry(f_form, placeholder_text="Ex: João Souza", width=250)
        self.entry_func_nome.grid(row=1, column=0, padx=(0, 10), pady=(0, 10))

        ctk.CTkLabel(f_form, text="Nome de Usuário (Login):").grid(row=0, column=1, sticky="w")
        self.entry_func_user = ctk.CTkEntry(f_form, placeholder_text="Ex: joao", width=180)
        self.entry_func_user.grid(row=1, column=1, pady=(0, 10))

        ctk.CTkLabel(f_form, text="Senha de Acesso:").grid(row=2, column=0, sticky="w")
        self.entry_func_senha = ctk.CTkEntry(f_form, show="*", placeholder_text="***", width=250)
        self.entry_func_senha.grid(row=3, column=0, padx=(0, 10), pady=(0, 10))

        ctk.CTkLabel(f_form, text="Cargo:").grid(row=2, column=1, sticky="w")
        self.combo_func_cargo = ctk.CTkOptionMenu(f_form, values=["Vendedor", "Admin"], width=180)
        self.combo_func_cargo.grid(row=3, column=1, pady=(0, 10))

        ctk.CTkButton(self.tab_funcionarios, text="➕ Cadastrar Funcionário", fg_color="#1F6AA5", command=self.cadastrar_funcionario).pack(anchor="w", padx=15, pady=5)

        ctk.CTkLabel(self.tab_funcionarios, text="Equipe Cadastrada:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=15, pady=(15, 5))

        self.scroll_equipe = ctk.CTkScrollableFrame(self.tab_funcionarios, height=180)
        self.scroll_equipe.pack(fill="x", padx=15, pady=5)

        self.carregar_lista_funcionarios()

    def cadastrar_funcionario(self):
        nome = self.entry_func_nome.get().strip()
        user = self.entry_func_user.get().strip()
        senha = self.entry_func_senha.get().strip()
        cargo = self.combo_func_cargo.get()

        if not nome or not user or not senha:
            messagebox.showwarning("Aviso", "Preencha todos os campos do funcionário.")
            return

        sucesso = banco.cadastrar_novo_usuario(user, senha, nome, cargo)
        if sucesso:
            messagebox.showinfo("Sucesso", f"Funcionário '{nome}' cadastrado!")
            self.entry_func_nome.delete(0, "end")
            self.entry_func_user.delete(0, "end")
            self.entry_func_senha.delete(0, "end")
            self.carregar_lista_funcionarios()
        else:
            messagebox.showerror("Erro", "O nome de usuário já existe.")

    def carregar_lista_funcionarios(self):
        """Atualiza a equipe com o mesmo padrão de renovação visual usado nas outras abas.

        Isso fortalece a coesão visual: cada área recarrega sua lista usando a mesma lógica.
        """
        self.limpar_container(self.scroll_equipe)

        equipe = banco.listar_todos_usuarios()
        for u in equipe:
            u_id, u_user, u_nome, u_cargo = u
            f_row = ctk.CTkFrame(self.scroll_equipe)
            f_row.pack(fill="x", padx=5, pady=2)

            txt = f"👤 {u_nome} (@{u_user}) - Cargo: {u_cargo}"
            ctk.CTkLabel(f_row, text=txt).pack(side="left", padx=10, pady=5)

    def montar_aba_historico(self):
        ctk.CTkLabel(self.tab_historico, text="Relatório Geral de Vendas Realizadas", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))

        self.scroll_historico = ctk.CTkScrollableFrame(self.tab_historico, height=450)
        self.scroll_historico.pack(fill="both", expand=True, padx=15, pady=10)

        self.carregar_historico_vendas()

    def carregar_historico_vendas(self):
        """Recarrega o histórico com a mesma estratégia de atualização visual do resto do app.

        Esse padrão define uma regra clara: todo conteúdo dinâmico é reconstruído em um container
        limpo antes de ser exibido, reduzindo erros visuais e inconsistências.
        """
        self.limpar_container(self.scroll_historico)

        vendas = banco.listar_historico_vendas()
        if not vendas:
            ctk.CTkLabel(self.scroll_historico, text="Nenhuma venda registrada ainda.").pack(pady=10)
            return

        for v in vendas:
            v_id, p_nome, valor, comprador, pagamento, parcelas, vendedor, data = v
            f_v = ctk.CTkFrame(self.scroll_historico)
            f_v.pack(fill="x", padx=5, pady=3)

            info_pagto = f"{pagamento} ({parcelas}x)" if parcelas > 1 else pagamento
            info = f"🛒 Item: {p_nome} | Valor: R$ {valor:.2f} | Pagamento: {info_pagto}\n👤 Comprador: {comprador} | Vendedor: {vendedor} | Data: {data}"
            ctk.CTkLabel(f_v, text=info, justify="left").pack(side="left", padx=10, pady=6)

    def montar_aba_configuracoes(self):
        ctk.CTkLabel(self.tab_config, text="Configurações da Loja", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=(15, 10))

        ctk.CTkLabel(self.tab_config, text="Nome do Bazar:").pack(anchor="w", padx=15, pady=(2, 0))
        self.entry_nome_bazar = ctk.CTkEntry(self.tab_config, width=350)
        self.entry_nome_bazar.pack(anchor="w", padx=15, pady=(0, 12))

        ctk.CTkLabel(self.tab_config, text="Logótipo do Bazar:").pack(anchor="w", padx=15, pady=(2, 0))
        frame_logo_btn = ctk.CTkFrame(self.tab_config, fg_color="transparent")
        frame_logo_btn.pack(anchor="w", padx=15, pady=(0, 15))

        ctk.CTkButton(frame_logo_btn, text="Escolher Imagem...", command=self.selecionar_logo).pack(side="left", padx=(0, 10))
        self.lbl_caminho_logo = ctk.CTkLabel(frame_logo_btn, text="Nenhuma imagem selecionada", text_color="gray")
        self.lbl_caminho_logo.pack(side="left")

        ctk.CTkButton(
            self.tab_config,
            text="💾 Salvar Configurações",
            fg_color="#2EB872",
            hover_color="#1E804B",
            command=self.salvar_configuracoes_loja
        ).pack(anchor="w", padx=15, pady=10)

    def selecionar_logo(self):
        caminho = filedialog.askopenfilename(filetypes=[("Imagens", "*.png;*.jpg;*.jpeg")])
        if caminho:
            self.caminho_logo_atual = caminho
            self.lbl_caminho_logo.configure(text=os.path.basename(caminho))

    def salvar_configuracoes_loja(self):
        novo_nome = self.entry_nome_bazar.get().strip()
        if not novo_nome:
            messagebox.showwarning("Aviso", "O nome do bazar não pode estar vazio.")
            return

        banco.salvar_configuracoes(novo_nome, self.caminho_logo_atual, self.meta_arrecadacao)
        messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
        self.carregar_configuracoes_sistema()

    def carregar_configuracoes_sistema(self):
        nome_bazar, logo_path, meta = banco.obter_configuracoes()
        self.meta_arrecadacao = float(meta)
        self.lbl_nome_bazar.configure(text=nome_bazar)
        self.entry_nome_bazar.delete(0, "end")
        self.entry_nome_bazar.insert(0, nome_bazar)

        if logo_path and os.path.exists(logo_path):
            self.caminho_logo_atual = logo_path
            self.lbl_caminho_logo.configure(text=os.path.basename(logo_path))
            try:
                img = Image.open(logo_path)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(70, 70))
                self.lbl_logo_img.configure(image=ctk_img)
            except Exception:
                self.lbl_logo_img.configure(image=None)
        else:
            self.caminho_logo_atual = ""
            self.lbl_caminho_logo.configure(text="Nenhuma imagem selecionada")
            self.lbl_logo_img.configure(image=None)

    def mudar_tema(self, novo_tema):
        ctk.set_appearance_mode(novo_tema)

    def mudar_cor_tema(self, nova_cor):
        self.cor_tema = nova_cor
        self.aplicar_cor_tema(self)

    def aplicar_cor_tema(self, container):
        cor_principal, cor_hover, cor_texto = CORES_TEMA[self.cor_tema]
        cores_destaque = {cores[0] for cores in CORES_TEMA.values()}

        for widget in container.winfo_children():
            if isinstance(widget, ctk.CTkButton):
                if widget.cget("fg_color") in cores_destaque:
                    widget.configure(
                        fg_color=cor_principal,
                        hover_color=cor_hover,
                        text_color=cor_texto
                    )
            elif isinstance(widget, ctk.CTkOptionMenu):
                widget.configure(
                    button_color=cor_principal,
                    button_hover_color=cor_hover,
                    text_color=cor_texto
                )
            elif isinstance(widget, ctk.CTkRadioButton):
                widget.configure(
                    fg_color=cor_principal,
                    hover_color=cor_hover,
                    text_color=cor_texto
                )
            elif isinstance(widget, ctk.CTkProgressBar):
                widget.configure(progress_color=cor_principal)
            elif isinstance(widget, ctk.CTkTabview):
                widget.configure(
                    segmented_button_selected_color=cor_principal,
                    segmented_button_selected_hover_color=cor_hover
                )

            self.aplicar_cor_tema(widget)

    def carregar_produtos_venda(self):
        """Carrega os produtos com layout flexível para garantir visibilidade dos botões.

        A limpeza do container centraliza a atualização do catálogo e reforça a
        coesão entre as ações do carrinho e a listagem de produtos.
        """
        self.limpar_container(self.scroll_produtos)

        registros = banco.listar_produtos_disponiveis()
        ids_carrinho = [item['id'] for item in self.carrinho]
        registros_disponiveis = [r for r in registros if r[0] not in ids_carrinho]

        if not registros_disponiveis:
            ctk.CTkLabel(self.scroll_produtos, text="Nenhum produto disponível.").pack(pady=10)
            return

        for reg in registros_disponiveis:
            item_id, nome, preco, cat, tipo, tam, cons, doador, status, desconto_percentual = reg

            if tipo == "Vestuário":
                obj = Roupa(
                    nome=nome,
                    preco_base=preco,
                    categoria=cat,
                    tamanho=tam,
                    conservacao=cons,
                    id_item=item_id,
                    desconto_percentual=desconto_percentual
                )
            elif tipo == "Artesanato":
                obj = Artesanato(nome=nome, preco_base=preco, categoria=cat, doador=doador, id_item=item_id)
            else:
                obj = ProdutoGeral(nome=nome, preco_base=preco, tipo_customizado=tipo, id_item=item_id)

            f_item = ctk.CTkFrame(self.scroll_produtos)
            f_item.pack(fill="x", padx=5, pady=3)

            preco_final = obj.calcular_preco_final()
            lbl_texto = f"{str(obj)} | R$ {preco_final:.2f}"
            
            # Ajuste dinâmico de layout usando wraplength para evitar cortes horizontais
            ctk.CTkLabel(f_item, text=lbl_texto, wraplength=260, justify="left").pack(side="left", padx=10, pady=5, fill="x", expand=True)

            prod_dict = {
                'id': item_id,
                'nome': nome,
                'valor_original': preco_final,
                'valor_final': preco_final,
                'desconto_venda': 0
            }
            ctk.CTkButton(
                f_item,
                text="➕ Carrinho",
                width=85,
                fg_color="#1F6AA5",
                hover_color="#144870",
                command=lambda p=prod_dict: self.adicionar_ao_carrinho(p)
            ).pack(side="right", padx=5, pady=5)

        self.aplicar_cor_tema(self.scroll_produtos)

    def atualizar_dashboard(self):
        """Atualiza a barra de progresso da meta com base no acumulado de vendas.

        Este ponto é um exemplo claro de regra de negócio centralizada: a UI apenas
        consulta o total do banco e renderiza o percentual, sem duplicar a lógica em
        vários trechos do sistema.
        """
        _, _, meta_banco = banco.obter_configuracoes()
        self.meta_arrecadacao = float(meta_banco)

        total_acumulado = banco.obter_total_vendas()
        if self.meta_arrecadacao > 0:
            porcentagem = max(0.0, min(1.0, total_acumulado / self.meta_arrecadacao))
            pct_exibida = porcentagem * 100
        else:
            porcentagem = 0.0
            pct_exibida = 0.0

        self.barra_progresso.set(porcentagem)
        self.lbl_meta_status.configure(
            text=f"R$ {total_acumulado:.2f} / R$ {self.meta_arrecadacao:.2f} ({pct_exibida:.0f}%)"
        )


if __name__ == "__main__":
    app = AplicacaoBazar()
    app.mainloop()