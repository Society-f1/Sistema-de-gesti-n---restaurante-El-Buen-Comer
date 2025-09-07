import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
from datetime import datetime
import os
import requests
from io import BytesIO

class RestauranteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión - Restaurante El Buen Comer")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Inicializar la base de datos
        self.inicializar_base_datos()
        
        # Datos de los menús con URLs de imágenes de ejemplo
        self.menus = {
            1: {
                "nombre": "Menú Ejecutivo", 
                "precio": 15000, 
                "descripcion": "Sopa del día, proteína, ensalada, postre y jugo",
                "imagen_url": "https://images.unsplash.com/photo-1551782450-a2132b4ba21d?w=400"
            },
            2: {
                "nombre": "Menú Vegetariano", 
                "precio": 12500, 
                "descripcion": "Crema de verduras, plato principal vegetariano, postre y jugo natural",
                "imagen_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400"
            },
            3: {
                "nombre": "Menú Light", 
                "precio": 14000, 
                "descripcion": "Ensalada fresca, proteína a la plancha, agua aromática",
                "imagen_url": "https://images.unsplash.com/photo-1511690656952-34342bb7c2f2?w=400"
            },
            4: {
                "nombre": "Menú Infantil", 
                "precio": 10000, 
                "descripcion": "Nuggets de pollo, papas fritas, refresco y helado",
                "imagen_url": "https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=400"
            },
            5: {
                "nombre": "Menú Internacional", 
                "precio": 18000, 
                "descripcion": "Plato típico de la semana, bebida internacional y postre especial",
                "imagen_url": "https://images.unsplash.com/photo-1544025162-d76694265947?w=400"
            },
            6: {
                "nombre": "Menú Especial del Chef", 
                "precio": 20000, 
                "descripcion": "Entrada, plato fuerte, postre gourmet y bebida premium",
                "imagen_url": "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=400"
            }
        }
        
        # Almacenar referencias a las imágenes
        self.imagenes = {}
        
        # Variables para múltiples pedidos
        self.pedido_actual = {
            "nombre": "",
            "menus_seleccionados": [],
            "cantidades": {}
        }
        
        # Cargar imágenes
        self.cargar_imagenes()
        
        # Crear la interfaz
        self.crear_interfaz()
        
        # Cargar datos iniciales
        self.actualizar_historial()
        self.actualizar_estadisticas()
        
    def cargar_imagenes(self):
        """Carga las imágenes desde las URLs"""
        try:
            for menu_id, menu_info in self.menus.items():
                response = requests.get(menu_info["imagen_url"])
                image_data = response.content
                image = Image.open(BytesIO(image_data))
                
                # Redimensionar la imagen
                image = image.resize((150, 100), Image.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                self.imagenes[menu_id] = photo
                
        except Exception as e:
            print(f"Error cargando imágenes: {e}")
            # Crear imágenes placeholder si hay error
            for menu_id in self.menus.keys():
                self.imagenes[menu_id] = None
        
    def inicializar_base_datos(self):
        """Inicializa la base de datos y crea las tablas si no existen"""
        self.conn = sqlite3.connect('restaurante.db')
        self.cursor = self.conn.cursor()
        
        # Crear tabla de pedidos si no existe
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_cliente TEXT NOT NULL,
                menu_seleccionado TEXT NOT NULL,
                precio_original REAL NOT NULL,
                iva REAL NOT NULL,
                servicio REAL NOT NULL,
                total REAL NOT NULL,
                cantidad INTEGER NOT NULL DEFAULT 1,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
        
    def crear_interfaz(self):
        # Crear notebook (pestañas) para diferentes secciones
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Pestaña para realizar pedidos
        frame_pedidos = ttk.Frame(notebook, padding=10)
        notebook.add(frame_pedidos, text="Realizar Pedido")
        
        # Pestaña para ver historial
        frame_historial = ttk.Frame(notebook, padding=10)
        notebook.add(frame_historial, text="Historial de Pedidos")
        
        # Pestaña para estadísticas
        frame_estadisticas = ttk.Frame(notebook, padding=10)
        notebook.add(frame_estadisticas, text="Estadísticas")
        
        # Configurar cada pestaña
        self.crear_pestana_pedidos(frame_pedidos)
        self.crear_pestana_historial(frame_historial)
        self.crear_pestana_estadisticas(frame_estadisticas)
        
    def crear_pestana_pedidos(self, parent):
        # Título
        titulo = ttk.Label(parent, text="NUEVO PEDIDO - RESTAURANTE EL BUEN COMER", 
                          font=("Arial", 16, "bold"), foreground="#8B4513")
        titulo.pack(pady=10)
        
        # Frame para entrada de nombre
        frame_nombre = ttk.Frame(parent)
        frame_nombre.pack(fill=tk.X, pady=10)
        
        lbl_nombre = ttk.Label(frame_nombre, text="Nombre del comensal:", font=("Arial", 12))
        lbl_nombre.pack(side=tk.LEFT, padx=(0, 10))
        
        self.entry_nombre = ttk.Entry(frame_nombre, width=40, font=("Arial", 12))
        self.entry_nombre.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Frame para mostrar menús en grid
        frame_menus = ttk.LabelFrame(parent, text="Menús Disponibles", padding=15)
        frame_menus.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Crear frame para el grid de menús
        grid_frame = ttk.Frame(frame_menus)
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear grid de 2 columnas para los menús
        row, col = 0, 0
        for i in range(1, 7):
            menu_frame = ttk.Frame(grid_frame, relief="solid", padding=15, borderwidth=2)
            menu_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            menu_frame.configure(style="Card.TFrame")
            
            # Configurar peso de las columnas para que se expandan
            grid_frame.columnconfigure(col, weight=1)
            grid_frame.rowconfigure(row, weight=1)
            
            # Mostrar imagen del menú
            if self.imagenes.get(i):
                img_label = ttk.Label(menu_frame, image=self.imagenes[i])
                img_label.pack(pady=(0, 10))
            
            # Información del menú
            lbl_nombre_menu = ttk.Label(menu_frame, text=self.menus[i]["nombre"], 
                                       font=("Arial", 12, "bold"), foreground="#8B4513")
            lbl_nombre_menu.pack(anchor=tk.W)
            
            lbl_descripcion = ttk.Label(menu_frame, text=self.menus[i]["descripcion"], 
                                       font=("Arial", 10), wraplength=250)
            lbl_descripcion.pack(anchor=tk.W, pady=(0, 10))
            
            lbl_precio = ttk.Label(menu_frame, text=f"Precio: Bs. {self.menus[i]['precio']:,.2f}", 
                                  font=("Arial", 11, "bold"), foreground="#228B22")
            lbl_precio.pack(anchor=tk.W, pady=(0, 10))
            
            # Frame para cantidad y botón de agregar
            frame_cantidad = ttk.Frame(menu_frame)
            frame_cantidad.pack(fill=tk.X, pady=5)
            
            lbl_cantidad = ttk.Label(frame_cantidad, text="Cantidad:", font=("Arial", 10))
            lbl_cantidad.pack(side=tk.LEFT, padx=(0, 5))
            
            spinbox_cantidad = ttk.Spinbox(frame_cantidad, from_=1, to=10, width=5, 
                                         font=("Arial", 10))
            spinbox_cantidad.set(1)
            spinbox_cantidad.pack(side=tk.LEFT, padx=(0, 10))
            
            # Botón para agregar al pedido
            btn_agregar = ttk.Button(frame_cantidad, text="Agregar",
                                    command=lambda m=i, s=spinbox_cantidad: self.agregar_al_pedido(m, s),
                                    style="Accent.TButton")
            btn_agregar.pack(side=tk.LEFT)
            
            # Alternar entre columnas
            col += 1
            if col > 1:
                col = 0
                row += 1
        
        # Frame para mostrar items del pedido actual
        self.frame_pedido_actual = ttk.LabelFrame(parent, text="🛒 Pedido Actual", padding=10)
        self.frame_pedido_actual.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Treeview para items del pedido actual
        columns = ("menu", "cantidad", "precio_unitario", "subtotal")
        self.tree_pedido = ttk.Treeview(self.frame_pedido_actual, columns=columns, show="headings", height=6)
        
        # Definir encabezados
        self.tree_pedido.heading("menu", text="Menú")
        self.tree_pedido.heading("cantidad", text="Cantidad")
        self.tree_pedido.heading("precio_unitario", text="Precio Unitario")
        self.tree_pedido.heading("subtotal", text="Subtotal")
        
        # Ajustar columnas
        self.tree_pedido.column("menu", width=250)
        self.tree_pedido.column("cantidad", width=100)
        self.tree_pedido.column("precio_unitario", width=150)
        self.tree_pedido.column("subtotal", width=150)
        
        # Scrollbar para el treeview del pedido
        scrollbar_pedido = ttk.Scrollbar(self.frame_pedido_actual, orient="vertical", command=self.tree_pedido.yview)
        self.tree_pedido.configure(yscrollcommand=scrollbar_pedido.set)
        
        self.tree_pedido.pack(side="left", fill="both", expand=True)
        scrollbar_pedido.pack(side="right", fill="y")
        
        # Label para el total del pedido
        self.lbl_total_pedido = ttk.Label(self.frame_pedido_actual, text="Total: Bs. 0.00", 
                                        font=("Arial", 12, "bold"), foreground="#FF0000")
        self.lbl_total_pedido.pack(pady=10)
        
        # Frame para los botones
        frame_botones = ttk.Frame(parent)
        frame_botones.pack(fill=tk.X, pady=10)
        
        btn_limpiar = ttk.Button(frame_botones, text="🗑️ Limpiar Pedido", 
                                command=self.limpiar_pedido,
                                style="Secondary.TButton")
        btn_limpiar.pack(side=tk.LEFT, padx=(0, 10))
        
        btn_finalizar = ttk.Button(frame_botones, text="✅ Finalizar y Guardar Pedido", 
                                  command=self.finalizar_pedido,
                                  style="Accent.TButton")
        btn_finalizar.pack(side=tk.RIGHT)
        
        # Configurar estilos
        self.configurar_estilos()
        
    def configurar_estilos(self):
        """Configura estilos personalizados para la aplicación"""
        style = ttk.Style()
        
        # Estilo para botones acentuados
        style.configure("Accent.TButton", 
                       font=("Arial", 10, "bold"),
                       foreground="white",
                       background="#28a745")
        
        # Estilo para botones secundarios
        style.configure("Secondary.TButton",
                       font=("Arial", 10),
                       foreground="#6c757d")
        
        # Estilo para frames con efecto de tarjeta
        style.configure("Card.TFrame", 
                       background="white",
                       relief="raised",
                       borderwidth=1)
        
    def crear_pestana_historial(self, parent):
        # Título
        titulo = ttk.Label(parent, text="📋 HISTORIAL DE PEDIDOS", 
                          font=("Arial", 16, "bold"), foreground="#8B4513")
        titulo.pack(pady=10)
        
        # Frame para controles de historial
        frame_controles = ttk.Frame(parent)
        frame_controles.pack(fill=tk.X, pady=10)
        
        btn_exportar = ttk.Button(frame_controles, text="📊 Exportar a CSV", 
                                 command=self.exportar_csv)
        btn_exportar.pack(side=tk.LEFT)
        
        # Treeview para mostrar el historial
        columns = ("id", "cliente", "menu", "cantidad", "precio", "iva", "servicio", "total", "fecha")
        self.tree = ttk.Treeview(parent, columns=columns, show="headings")
        
        # Definir encabezados
        self.tree.heading("id", text="ID")
        self.tree.heading("cliente", text="Cliente")
        self.tree.heading("menu", text="Menú")
        self.tree.heading("cantidad", text="Cantidad")
        self.tree.heading("precio", text="Precio")
        self.tree.heading("iva", text="IVA")
        self.tree.heading("servicio", text="Servicio")
        self.tree.heading("total", text="Total")
        self.tree.heading("fecha", text="Fecha")
        
        # Ajustar columnas
        self.tree.column("id", width=50)
        self.tree.column("cliente", width=120)
        self.tree.column("menu", width=150)
        self.tree.column("cantidad", width=70)
        self.tree.column("precio", width=80)
        self.tree.column("iva", width=80)
        self.tree.column("servicio", width=80)
        self.tree.column("total", width=100)
        self.tree.column("fecha", width=120)
        
        # Scrollbar para el treeview
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def crear_pestana_estadisticas(self, parent):
        # Título
        titulo = ttk.Label(parent, text="📈 ESTADÍSTICAS DEL RESTAURANTE", 
                          font=("Arial", 16, "bold"), foreground="#8B4513")
        titulo.pack(pady=10)
        
        # Frame para estadísticas
        frame_stats = ttk.Frame(parent)
        frame_stats.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Crear grid para estadísticas
        stats_grid = ttk.Frame(frame_stats)
        stats_grid.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Estadísticas en grid 2x3
        self.lbl_total_pedidos = self.crear_stat_card(stats_grid, 0, 0, "📦 Total Pedidos", "0")
        self.lbl_ingresos_totales = self.crear_stat_card(stats_grid, 0, 1, "💰 Ingresos Totales", "Bs. 0.00")
        self.lbl_menu_popular = self.crear_stat_card(stats_grid, 0, 2, "🏆 Menú Más Popular", "-")
        self.lbl_promedio_ticket = self.crear_stat_card(stats_grid, 1, 0, "📊 Ticket Promedio", "Bs. 0.00")
        self.lbl_ingresos_iva = self.crear_stat_card(stats_grid, 1, 1, "🧾 Total IVA", "Bs. 0.00")
        self.lbl_ingresos_servicio = self.crear_stat_card(stats_grid, 1, 2, "💁 Total Servicio", "Bs. 0.00")
        
    def crear_stat_card(self, parent, row, col, titulo, valor):
        """Crea una tarjeta de estadística"""
        card = ttk.Frame(parent, relief="solid", padding=15, borderwidth=1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.configure(style="Card.TFrame")
        
        parent.columnconfigure(col, weight=1)
        parent.rowconfigure(row, weight=1)
        
        lbl_titulo = ttk.Label(card, text=titulo, font=("Arial", 10), foreground="#6c757d")
        lbl_titulo.pack()
        
        lbl_valor = ttk.Label(card, text=valor, font=("Arial", 12, "bold"), foreground="#007bff")
        lbl_valor.pack(pady=(5, 0))
        
        return lbl_valor
        
    def agregar_al_pedido(self, numero_menu, spinbox_cantidad):
        """Agrega un menú al pedido actual"""
        try:
            cantidad = int(spinbox_cantidad.get())
            if cantidad <= 0:
                messagebox.showerror("Error", "La cantidad debe ser mayor a 0.")
                return
                
            # Actualizar el pedido actual
            nombre_cliente = self.entry_nombre.get().strip()
            if not nombre_cliente:
                messagebox.showerror("Error", "Por favor, ingrese su nombre primero.")
                return
                
            self.pedido_actual["nombre"] = nombre_cliente
            
            # Agregar o actualizar la cantidad del menú
            if numero_menu in self.pedido_actual["cantidades"]:
                self.pedido_actual["cantidades"][numero_menu] += cantidad
            else:
                self.pedido_actual["cantidades"][numero_menu] = cantidad
                self.pedido_actual["menus_seleccionados"].append(numero_menu)
            
            # Actualizar la visualización del pedido
            self.actualizar_pedido_visualizacion()
            
            messagebox.showinfo("Éxito", f"Se agregaron {cantidad} {self.menus[numero_menu]['nombre']} al pedido.")
            
        except ValueError:
            messagebox.showerror("Error", "Por favor, ingrese una cantidad válida.")
    
    def actualizar_pedido_visualizacion(self):
        """Actualiza la visualización del pedido actual"""
        # Limpiar treeview
        for item in self.tree_pedido.get_children():
            self.tree_pedido.delete(item)
        
        total_pedido = 0
        
        # Agregar items al treeview
        for menu_id, cantidad in self.pedido_actual["cantidades"].items():
            menu = self.menus[menu_id]
            subtotal = menu["precio"] * cantidad
            
            self.tree_pedido.insert("", "end", values=(
                menu["nombre"],
                cantidad,
                f"Bs. {menu['precio']:,.2f}",
                f"Bs. {subtotal:,.2f}"
            ))
            
            total_pedido += subtotal
        
        # Actualizar el total
        self.lbl_total_pedido.config(text=f"Total: Bs. {total_pedido:,.2f}")
    
    def limpiar_pedido(self):
        """Limpia el pedido actual"""
        self.pedido_actual = {
            "nombre": "",
            "menus_seleccionados": [],
            "cantidades": {}
        }
        self.entry_nombre.delete(0, tk.END)
        
        # Limpiar visualización
        for item in self.tree_pedido.get_children():
            self.tree_pedido.delete(item)
        self.lbl_total_pedido.config(text="Total: Bs. 0.00")
    
    def finalizar_pedido(self):
        """Finaliza y guarda el pedido actual"""
        if not self.pedido_actual["nombre"] or not self.pedido_actual["menus_seleccionados"]:
            messagebox.showerror("Error", "No hay items en el pedido actual.")
            return
        
        # Guardar cada menú del pedido
        for menu_id, cantidad in self.pedido_actual["cantidades"].items():
            menu = self.menus[menu_id]
            precio_original = menu["precio"] * cantidad
            iva = precio_original * 0.16
            servicio = precio_original * 0.10
            total = precio_original + iva + servicio
            
            # Guardar en la base de datos
            self.guardar_pedido(
                self.pedido_actual["nombre"], 
                menu["nombre"], 
                precio_original, 
                iva, 
                servicio, 
                total,
                cantidad
            )
        
        messagebox.showinfo("Éxito", "Pedido registrado correctamente en la base de datos.")
        
        # Actualizar automáticamente las otras pestañas
        self.actualizar_historial()
        self.actualizar_estadisticas()
        
        # Limpiar pedido para nuevo registro
        self.limpiar_pedido()
    
    def guardar_pedido(self, nombre, menu, precio, iva, servicio, total, cantidad):
        """Guarda el pedido en la base de datos"""
        try:
            self.cursor.execute(
                "INSERT INTO pedidos (nombre_cliente, menu_seleccionado, precio_original, iva, servicio, total, cantidad) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (nombre, menu, precio, iva, servicio, total, cantidad)
            )
            self.conn.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar en la base de datos: {str(e)}")
    
    def actualizar_historial(self):
        """Actualiza el treeview con los pedidos de la base de datos"""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Obtener pedidos de la base de datos
        try:
            self.cursor.execute("SELECT * FROM pedidos ORDER BY fecha DESC")
            pedidos = self.cursor.fetchall()
            
            for pedido in pedidos:
                # Formatear valores monetarios
                valores_formateados = [
                    pedido[0],  # ID
                    pedido[1],  # Cliente
                    pedido[2],  # Menú
                    pedido[7],  # Cantidad
                    f"Bs. {pedido[3]:,.2f}",  # Precio
                    f"Bs. {pedido[4]:,.2f}",  # IVA
                    f"Bs. {pedido[5]:,.2f}",  # Servicio
                    f"Bs. {pedido[6]:,.2f}",  # Total
                    pedido[8]   # Fecha
                ]
                self.tree.insert("", "end", values=valores_formateados)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar el historial: {str(e)}")
    
    def actualizar_estadisticas(self):
        """Actualiza las estadísticas con datos de la base de datos"""
        try:
            # Total de pedidos (items)
            self.cursor.execute("SELECT COUNT(*) FROM pedidos")
            total_pedidos = self.cursor.fetchone()[0]
            self.lbl_total_pedidos.config(text=f"{total_pedidos}")
            
            # Ingresos totales
            self.cursor.execute("SELECT SUM(total) FROM pedidos")
            ingresos_totales = self.cursor.fetchone()[0] or 0
            self.lbl_ingresos_totales.config(text=f"Bs. {ingresos_totales:,.2f}")
            
            # Menú más popular (por cantidad de items vendidos)
            self.cursor.execute("""
                SELECT menu_seleccionado, SUM(cantidad) as total_vendido 
                FROM pedidos 
                GROUP BY menu_seleccionado 
                ORDER BY total_vendido DESC 
                LIMIT 1
            """)
            resultado = self.cursor.fetchone()
            menu_popular = resultado[0] if resultado else "No hay datos"
            self.lbl_menu_popular.config(text=f"{menu_popular}")
            
            # Ticket promedio
            self.cursor.execute("""
                SELECT nombre_cliente, SUM(total) as total_cliente 
                FROM pedidos 
                GROUP BY nombre_cliente
            """)
            tickets = self.cursor.fetchall()
            ticket_promedio = sum(t[1] for t in tickets) / len(tickets) if tickets else 0
            self.lbl_promedio_ticket.config(text=f"Bs. {ticket_promedio:,.2f}")
            
            # Total IVA recaudado
            self.cursor.execute("SELECT SUM(iva) FROM pedidos")
            total_iva = self.cursor.fetchone()[0] or 0
            self.lbl_ingresos_iva.config(text=f"Bs. {total_iva:,.2f}")
            
            # Total servicio recaudado
            self.cursor.execute("SELECT SUM(servicio) FROM pedidos")
            total_servicio = self.cursor.fetchone()[0] or 0
            self.lbl_ingresos_servicio.config(text=f"Bs. {total_servicio:,.2f}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar estadísticas: {str(e)}")
    
    def exportar_csv(self):
        """Exporta el historial a un archivo CSV"""
        try:
            import csv
            from tkinter import filedialog
            
            # Solicitar ubicación para guardar el archivo
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if not file_path:
                return
                
            # Obtener todos los pedidos
            self.cursor.execute("SELECT * FROM pedidos ORDER BY fecha DESC")
            pedidos = self.cursor.fetchall()
            
            # Escribir archivo CSV
            with open(file_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                # Escribir encabezados
                writer.writerow(['ID', 'Cliente', 'Menú', 'Precio', 'IVA', 'Servicio', 'Total', 'Cantidad', 'Fecha'])
                # Escribir datos
                writer.writerows(pedidos)
                
            messagebox.showinfo("Éxito", f"Datos exportados correctamente a {file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")
    
    def __del__(self):
        """Cierra la conexión a la base de datos cuando se destruye la aplicación"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = RestauranteApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()