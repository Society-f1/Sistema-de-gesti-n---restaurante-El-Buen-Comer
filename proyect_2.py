import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
#importamos la libraria tkinter asi como las funciones correspondientes de la libreria#

class RestauranteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión - Restaurante El Buen Comer") #definimos las caracteristica de la ventana,tamaño, titulo y color#
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Inicializar la base de datos
        self.inicializar_base_datos()
        
        # Datos de los menús
        self.menus = {
            1: {"nombre": "Menú Ejecutivo", "precio": 15000, "descripcion": "Sopa del día, proteína, ensalada, postre y jugo"},
            2: {"nombre": "Menú Vegetariano", "precio": 12500, "descripcion": "Crema de verduras, plato principal vegetariano, postre y jugo natural"},
            3: {"nombre": "Menú Light", "precio": 14000, "descripcion": "Ensalada fresca, proteína a la plancha, agua aromática"},
            4: {"nombre": "Menú Infantil", "precio": 10000, "descripcion": "Nuggets de pollo, papas fritas, refresco y helado"},
            5: {"nombre": "Menú Internacional", "precio": 18000, "descripcion": "Plato típico de la semana, bebida internacional y postre especial"},
            6: {"nombre": "Menú Especial del Chef", "precio": 20000, "descripcion": "Entrada, plato fuerte, postre gourmet y bebida premium"}
        }
        
        # Crear la interfaz
        self.crear_interfaz()
        
        # Cargar datos iniciales
        self.actualizar_historial()
        self.actualizar_estadisticas()
        #iniciamos la base de datos#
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
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insertar menús en la base de datos si no existen
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS menus (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                precio REAL NOT NULL,
                descripcion TEXT NOT NULL
            )
        ''')
        
        # Datos de menús de ejemplo
        menus_data = [
            (1, "Menú Ejecutivo", 15000, "Sopa del día, proteína, ensalada, postre y jugo"),
            (2, "Menú Vegetariano", 12500, "Crema de verduras, plato principal vegetariano, postre y jugo natural"),
            (3, "Menú Light", 14000, "Ensalada fresca, proteína a la plancha, agua aromática"),
            (4, "Menú Infantil", 10000, "Nuggets de pollo, papas fritas, refresco y helado"),
            (5, "Menú Internacional", 18000, "Plato típico de la semana, bebida internacional y postre especial"),
            (6, "Menú Especial del Chef", 20000, "Entrada, plato fuerte, postre gourmet y bebida premium")
        ]
        
        # Insertar menús si la tabla está vacía
        self.cursor.execute("SELECT COUNT(*) FROM menus")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.executemany(
                "INSERT INTO menus (id, nombre, precio, descripcion) VALUES (?, ?, ?, ?)",
                menus_data
            )
        
        self.conn.commit()
        #Caracteristicas de las pestañas#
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
        
        # Inicializar variables
        self.menu_seleccionado = None
        
    def crear_pestana_pedidos(self, parent):
        # Título
        # Pestaña de crear pedido
        titulo = ttk.Label(parent, text="NUEVO PEDIDO - RESTAURANTE EL BUEN COMER", 
                          font=("Arial", 14, "bold"), foreground="#8B4513")
        titulo.pack(pady=10)
        
        # Frame para entrada de nombre
        frame_nombre = ttk.Frame(parent)
        frame_nombre.pack(fill=tk.X, pady=10)
        
        lbl_nombre = ttk.Label(frame_nombre, text="Nombre del comensal:", font=("Arial", 10))
        lbl_nombre.pack(side=tk.LEFT, padx=(0, 10))
        # Imput Nombre del comensal
        self.entry_nombre = ttk.Entry(frame_nombre, width=40, font=("Arial", 10))
        self.entry_nombre.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Frame para mostrar menús
        frame_menus = ttk.LabelFrame(parent, text="Menús Disponibles", padding=10)
        frame_menus.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Crear canvas y scrollbar para los menús
        canvas = tk.Canvas(frame_menus)
        scrollbar = ttk.Scrollbar(frame_menus, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Crear botones para cada uno de los 6 menú
        for i in range(1, 7):
            menu_frame = ttk.Frame(scrollable_frame, relief="solid", padding=10)
            menu_frame.pack(fill=tk.X, pady=5, padx=5)
            menu_frame.config(borderwidth=1)
            
            # Información del menú
            lbl_nombre_menu = ttk.Label(menu_frame, text=self.menus[i]["nombre"], 
                                       font=("Arial", 11, "bold"), foreground="#8B4513")
            lbl_nombre_menu.pack(anchor=tk.W)
            
            lbl_descripcion = ttk.Label(menu_frame, text=self.menus[i]["descripcion"], 
                                       font=("Arial", 9))
            lbl_descripcion.pack(anchor=tk.W, pady=(0, 5))
            
            lbl_precio = ttk.Label(menu_frame, text=f"Precio: Bs. {self.menus[i]['precio']:,.2f}", 
                                  font=("Arial", 10, "bold"), foreground="#228B22")
            lbl_precio.pack(anchor=tk.W)
            
            # Botón para seleccionar este menú con el metodo de seleccionar menu
            btn_seleccionar = ttk.Button(menu_frame, text="Seleccionar este menú",
                                        command=lambda m=i: self.seleccionar_menu(m))
            btn_seleccionar.pack(pady=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Frame para el botón de generar reporte
        frame_botones = ttk.Frame(parent)
        frame_botones.pack(fill=tk.X, pady=10)
        
        btn_reporte = ttk.Button(frame_botones, text="Generar Reporte y Guardar", 
                                command=self.generar_reporte)
        btn_reporte.pack(side=tk.RIGHT)
        
        # Frame para mostrar el reporte
        self.frame_reporte = ttk.LabelFrame(parent, text="Reporte de Consumo", padding=10)
        self.frame_reporte.pack(fill=tk.BOTH, expand=True, pady=10)
        # creacion de una label para mostrar el historial
    def crear_pestana_historial(self, parent):
        # Título
        titulo = ttk.Label(parent, text="HISTORIAL DE PEDIDOS", 
                          font=("Arial", 14, "bold"), foreground="#8B4513")
        titulo.pack(pady=10)
        
        # Frame para controles de historial
        frame_controles = ttk.Frame(parent)
        frame_controles.pack(fill=tk.X, pady=10)
        
        btn_exportar = ttk.Button(frame_controles, text="Exportar a CSV", 
                                 command=self.exportar_csv)
        btn_exportar.pack(side=tk.LEFT)
        
        # Treeview para mostrar el historial
        columns = ("id", "cliente", "menu", "precio", "iva", "servicio", "total", "fecha")
        self.tree = ttk.Treeview(parent, columns=columns, show="headings")
        
        # Definir encabezados
        self.tree.heading("id", text="ID")
        self.tree.heading("cliente", text="Cliente")
        self.tree.heading("menu", text="Menú")
        self.tree.heading("precio", text="Precio")
        self.tree.heading("iva", text="IVA")
        self.tree.heading("servicio", text="Servicio")
        self.tree.heading("total", text="Total")
        self.tree.heading("fecha", text="Fecha")
        
        # Ajustar columnas
        self.tree.column("id", width=50)
        self.tree.column("cliente", width=120)
        self.tree.column("menu", width=150)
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
        #creamos una pestaña para mostrar estadisticas
    def crear_pestana_estadisticas(self, parent):
        # Título
        titulo = ttk.Label(parent, text="ESTADÍSTICAS DEL RESTAURANTE", 
                          font=("Arial", 14, "bold"), foreground="#8B4513")
        titulo.pack(pady=10)
        
        # Frame para estadísticas
        frame_stats = ttk.Frame(parent)
        frame_stats.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Estadísticas
        self.lbl_total_pedidos = ttk.Label(frame_stats, text="Total de pedidos: 0", 
                                         font=("Arial", 10))
        self.lbl_total_pedidos.pack(anchor=tk.W, pady=5)
        
        self.lbl_ingresos_totales = ttk.Label(frame_stats, text="Ingresos totales: Bs. 0.00", 
                                            font=("Arial", 10))
        self.lbl_ingresos_totales.pack(anchor=tk.W, pady=5)
        
        self.lbl_menu_popular = ttk.Label(frame_stats, text="Menú más popular: -", 
                                        font=("Arial", 10))
        self.lbl_menu_popular.pack(anchor=tk.W, pady=5)
        
        self.lbl_promedio_ticket = ttk.Label(frame_stats, text="Ticket promedio: Bs. 0.00", 
                                           font=("Arial", 10))
        self.lbl_promedio_ticket.pack(anchor=tk.W, pady=5)
        
        self.lbl_ingresos_iva = ttk.Label(frame_stats, text="Total IVA recaudado: Bs. 0.00", 
                                        font=("Arial", 10))
        self.lbl_ingresos_iva.pack(anchor=tk.W, pady=5)
        
        self.lbl_ingresos_servicio = ttk.Label(frame_stats, text="Total servicio recaudado: Bs. 0.00", 
                                             font=("Arial", 10))
        self.lbl_ingresos_servicio.pack(anchor=tk.W, pady=5)
        
    def seleccionar_menu(self, numero_menu):
        self.menu_seleccionado = numero_menu
        messagebox.showinfo("Menú Seleccionado", 
                           f"Has seleccionado: {self.menus[numero_menu]['nombre']}")
        
    def generar_reporte(self):
        # Limpiar frame de reporte
        for widget in self.frame_reporte.winfo_children():
            widget.destroy()
            
        # Validaciones
        # Gestor de errores para evitar imputs vacios
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Por favor, ingrese su nombre.")
            return
        # Gestor de errores para evitar lista d menu vacia    
        if self.menu_seleccionado is None:
            messagebox.showerror("Error", "Por favor, seleccione un menú.")
            return
        # Calcular iva, total, precio original   
        # Obtener datos del menú seleccionado
        menu = self.menus[self.menu_seleccionado]
        precio_original = menu["precio"]
        iva = precio_original * 0.16
        servicio = precio_original * 0.10
        total = precio_original + iva + servicio
        
        # Guardar en la base de datos
        self.guardar_pedido(nombre, menu["nombre"], precio_original, iva, servicio, total)
        
        # Crear etiquetas para mostrar el reporte
        datos = [
            ("Nombre del comensal:", nombre),
            ("Menú elegido:", menu["nombre"]),
            ("Precio original:", f"Bs. {precio_original:,.2f}"),
            ("IVA (16%):", f"Bs. {iva:,.2f}"),
            ("Servicio (10%):", f"Bs. {servicio:,.2f}"),
            ("TOTAL A PAGAR:", f"Bs. {total:,.2f}")
        ]
        # Crear reporte recorreindo el pedido
        for i, (etiqueta, valor) in enumerate(datos):
            lbl_etiqueta = ttk.Label(self.frame_reporte, text=etiqueta, font=("Arial", 10, "bold"))
            lbl_etiqueta.grid(row=i, column=0, sticky=tk.W, pady=2, padx=(0, 10))
            
            lbl_valor = ttk.Label(self.frame_reporte, text=valor, font=("Arial", 10))
            lbl_valor.grid(row=i, column=1, sticky=tk.W, pady=2)
            
            # Resaltar el total
            if i == len(datos) - 1:
                lbl_etiqueta.configure(foreground="#FF0000")
                lbl_valor.configure(foreground="#FF0000", font=("Arial", 12, "bold"))
        
        messagebox.showinfo("Éxito", "Pedido registrado correctamente en la base de datos.")
        
        # Actualizar automáticamente las otras pestañas
        self.actualizar_historial()
        self.actualizar_estadisticas()
        
        # Limpiar selección para nuevo pedido
        self.menu_seleccionado = None
        self.entry_nombre.delete(0, tk.END)
        
    def guardar_pedido(self, nombre, menu, precio, iva, servicio, total):
        """Guarda el pedido en la base de datos"""
        try:
            self.cursor.execute(
                "INSERT INTO pedidos (nombre_cliente, menu_seleccionado, precio_original, iva, servicio, total) VALUES (?, ?, ?, ?, ?, ?)",
                (nombre, menu, precio, iva, servicio, total)
            )
            self.conn.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar en la base de datos: {str(e)}")
            # Gestor de errores tipo string almacenado en la variable e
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
                    f"Bs. {pedido[3]:,.2f}",  # Precio
                    f"Bs. {pedido[4]:,.2f}",  # IVA
                    f"Bs. {pedido[5]:,.2f}",  # Servicio
                    f"Bs. {pedido[6]:,.2f}",  # Total
                    pedido[7]   # Fecha
                ]
                self.tree.insert("", "end", values=valores_formateados)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar el historial: {str(e)}")
    
    def actualizar_estadisticas(self):
        """Actualiza las estadísticas con datos de la base de datos"""
        try:
            # Total de pedidos
            self.cursor.execute("SELECT COUNT(*) FROM pedidos")
            total_pedidos = self.cursor.fetchone()[0]
            self.lbl_total_pedidos.config(text=f"Total de pedidos: {total_pedidos}")
            
            # Ingresos totales
            self.cursor.execute("SELECT SUM(total) FROM pedidos")
            ingresos_totales = self.cursor.fetchone()[0] or 0
            self.lbl_ingresos_totales.config(text=f"Ingresos totales: Bs. {ingresos_totales:,.2f}")
            
            # Menú más popular tomado de la base de datos
            self.cursor.execute("""
                SELECT menu_seleccionado, COUNT(*) as cantidad 
                FROM pedidos 
                GROUP BY menu_seleccionado 
                ORDER BY cantidad DESC 
                LIMIT 1
            """)
            resultado = self.cursor.fetchone()
            menu_popular = resultado[0] if resultado else "No hay datos"
            cantidad_popular = resultado[1] if resultado else 0
            self.lbl_menu_popular.config(text=f"Menú más popular: {menu_popular} ({cantidad_popular} pedidos)")
            
            # Ticket promedio
            ticket_promedio = ingresos_totales / total_pedidos if total_pedidos > 0 else 0
            self.lbl_promedio_ticket.config(text=f"Ticket promedio: Bs. {ticket_promedio:,.2f}")
            
            # Total IVA recaudado
            self.cursor.execute("SELECT SUM(iva) FROM pedidos")
            total_iva = self.cursor.fetchone()[0] or 0
            self.lbl_ingresos_iva.config(text=f"Total IVA recaudado: Bs. {total_iva:,.2f}")
            
            # Total servicio recaudado
            self.cursor.execute("SELECT SUM(servicio) FROM pedidos")
            total_servicio = self.cursor.fetchone()[0] or 0
            self.lbl_ingresos_servicio.config(text=f"Total servicio recaudado: Bs. {total_servicio:,.2f}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar estadísticas: {str(e)}") # Controlador de error
    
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
                writer.writerow(['ID', 'Cliente', 'Menú', 'Precio', 'IVA', 'Servicio', 'Total', 'Fecha'])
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