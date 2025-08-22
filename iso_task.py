
import hashlib
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import re
from pathlib import Path


class VerificadorHashGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Verificador de Integridad - Ubuntu ISO")
        self.root.geometry("650x500")
        self.root.resizable(False, False)

        # Variables
        self.archivo_iso = ""
        self.archivo_hash = ""
        self.verificando = False

        self.crear_interfaz()

    def crear_interfaz(self):
        """Crea la interfaz gráfica"""

        # Título
        titulo = tk.Label(self.root, text="Verificador de Integridad Ubuntu ISO",
                          font=("Arial", 16, "bold"))
        titulo.pack(pady=20)

        # Frame principal
        frame_principal = tk.Frame(self.root)
        frame_principal.pack(padx=20, pady=10, fill="both", expand=True)

        # Sección archivo ISO
        frame_iso = tk.LabelFrame(
            frame_principal, text="Archivo ISO", padx=10, pady=10)
        frame_iso.pack(fill="x", pady=5)

        self.label_iso = tk.Label(frame_iso, text="Ningún archivo seleccionado",
                                  wraplength=500, justify="left")
        self.label_iso.pack(side="left", fill="x", expand=True)

        btn_iso = tk.Button(frame_iso, text="Seleccionar ISO",
                            command=self.seleccionar_iso, width=15)
        btn_iso.pack(side="right", padx=5)

        # Sección archivo checksums
        frame_hash = tk.LabelFrame(
            frame_principal, text="Archivo Checksums", padx=10, pady=10)
        frame_hash.pack(fill="x", pady=5)

        self.label_hash = tk.Label(frame_hash, text="Ningún archivo seleccionado",
                                   wraplength=500, justify="left")
        self.label_hash.pack(side="left", fill="x", expand=True)

        btn_hash = tk.Button(frame_hash, text="Seleccionar Hash",
                             command=self.seleccionar_hash, width=15)
        btn_hash.pack(side="right", padx=5)

        # Botón verificar (antes del área de resultados)
        self.btn_verificar = tk.Button(frame_principal, text="Verificar Integridad",
                                       command=self.iniciar_verificacion,
                                       font=("Arial", 12, "bold"), height=2,
                                       bg="#4CAF50", fg="white", width=20)
        self.btn_verificar.pack(pady=15)

        # Barra de progreso
        self.progreso = ttk.Progressbar(frame_principal, mode='indeterminate')
        self.progreso.pack(fill="x", pady=(0, 10))

        # Área de resultados
        frame_resultado = tk.LabelFrame(
            frame_principal, text="Resultado", padx=10, pady=10)
        frame_resultado.pack(fill="both", expand=True, pady=5)

        self.texto_resultado = tk.Text(frame_resultado, height=6, width=70,
                                       wrap="word", state="disabled")
        self.texto_resultado.pack(fill="both", expand=True)

        # Información inicial
        self.agregar_texto(
            "Seleccione el archivo ISO y el archivo de checksums para comenzar.\n")
        self.agregar_texto(
            "Archivos soportados: SHA256SUMS, SHA1SUMS, MD5SUMS\n")

    def seleccionar_iso(self):
        """Abre diálogo para seleccionar archivo ISO"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo ISO",
            filetypes=[
                ("Archivos ISO", "*.iso"),
                ("Todos los archivos", "*.*")
            ]
        )

        if archivo:
            self.archivo_iso = archivo
            nombre = Path(archivo).name
            self.label_iso.config(text=f"{nombre}")
            self.agregar_texto(f"Archivo ISO seleccionado: {nombre}\n")

    def seleccionar_hash(self):
        """Abre diálogo para seleccionar archivo de checksums"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de checksums",
            filetypes=[
                ("Archivos de checksums", "SHA256SUMS*;SHA1SUMS*;MD5SUMS*"),
                ("Archivos de texto", "*.txt"),
                ("Todos los archivos", "*.*")
            ]
        )

        if archivo:
            self.archivo_hash = archivo
            nombre = Path(archivo).name
            self.label_hash.config(text=f"{nombre}")
            self.agregar_texto(f"Archivo checksums seleccionado: {nombre}\n")

    def agregar_texto(self, texto):
        """Agrega texto al área de resultados"""
        self.texto_resultado.config(state="normal")
        self.texto_resultado.insert("end", texto)
        self.texto_resultado.see("end")
        self.texto_resultado.config(state="disabled")
        self.root.update()

    def limpiar_resultado(self):
        """Limpia el área de resultados"""
        self.texto_resultado.config(state="normal")
        self.texto_resultado.delete(1.0, "end")
        self.texto_resultado.config(state="disabled")

    def iniciar_verificacion(self):
        """Inicia el proceso de verificación en un hilo separado"""
        if not self.archivo_iso:
            messagebox.showerror("Error", "Seleccione un archivo ISO")
            return

        if not self.archivo_hash:
            messagebox.showerror("Error", "Seleccione un archivo de checksums")
            return

        if self.verificando:
            messagebox.showwarning(
                "Advertencia", "Ya hay una verificación en proceso")
            return

        self.verificando = True
        self.btn_verificar.config(state="disabled", text="Verificando...")
        self.progreso.start()
        self.limpiar_resultado()

        # Ejecutar verificación en hilo separado
        hilo = threading.Thread(target=self.verificar_integridad)
        hilo.daemon = True
        hilo.start()

    def verificar_integridad(self):
        """Proceso principal de verificación"""
        try:
            self.agregar_texto("Iniciando verificación de integridad...\n")
            self.agregar_texto("-" * 50 + "\n")

            # Leer hash esperado
            hash_esperado, algoritmo = self.leer_hash_desde_archivo()
            if not hash_esperado:
                return

            # Calcular hash del archivo
            hash_calculado = self.calcular_hash_archivo(algoritmo)
            if not hash_calculado:
                return

            # Comparar resultados
            self.agregar_texto("\nComparando hashes:\n")
            self.agregar_texto(f"Esperado:  {hash_esperado}\n")
            self.agregar_texto(f"Calculado: {hash_calculado}\n\n")

            if hash_calculado.lower() == hash_esperado.lower():
                self.agregar_texto("VERIFICACION EXITOSA\n")
                self.agregar_texto(
                    "El archivo es integro y seguro para usar.\n")
                messagebox.showinfo(
                    "Éxito", "Verificación exitosa\nEl archivo ISO es válido")
            else:
                self.agregar_texto("VERIFICACION FALLIDA\n")
                self.agregar_texto(
                    "El archivo puede estar corrupto o modificado.\n")
                self.agregar_texto(
                    "Recomendación: Descargar nuevamente el archivo.\n")
                messagebox.showerror(
                    "Error", "Verificación fallida\nEl archivo puede estar corrupto")

        except Exception as e:
            self.agregar_texto(f"Error durante la verificación: {str(e)}\n")
            messagebox.showerror(
                "Error", f"Error durante la verificación: {str(e)}")

        finally:
            self.verificando = False
            self.progreso.stop()
            self.btn_verificar.config(
                state="normal", text="Verificar Integridad")

    def leer_hash_desde_archivo(self):
        """Extrae el hash del archivo de checksums"""
        try:
            self.agregar_texto(f"Leyendo archivo de checksums...\n")

            with open(self.archivo_hash, 'r', encoding='utf-8') as archivo:
                contenido = archivo.read()

            nombre_iso = Path(self.archivo_iso).name

            # Buscar el hash
            patrones = [
                rf'^([a-fA-F0-9]+)\s+\*?{re.escape(nombre_iso)}$',
                rf'^([a-fA-F0-9]+)\s+{re.escape(nombre_iso)}$',
                rf'([a-fA-F0-9]+).*{re.escape(nombre_iso)}'
            ]

            for patron in patrones:
                match = re.search(patron, contenido,
                                  re.MULTILINE | re.IGNORECASE)
                if match:
                    hash_encontrado = match.group(1).lower()

                    # Detectar algoritmo
                    if len(hash_encontrado) == 32:
                        algoritmo = 'md5'
                    elif len(hash_encontrado) == 40:
                        algoritmo = 'sha1'
                    elif len(hash_encontrado) == 64:
                        algoritmo = 'sha256'
                    else:
                        algoritmo = 'sha256'

                    self.agregar_texto(
                        f"Hash esperado ({algoritmo.upper()}): {hash_encontrado}\n")
                    return hash_encontrado, algoritmo

            self.agregar_texto(f"No se encontró el hash para {nombre_iso}\n")
            messagebox.showerror(
                "Error", f"No se encontró el hash para {nombre_iso}")
            return None, None

        except Exception as e:
            self.agregar_texto(f"Error al leer checksums: {str(e)}\n")
            messagebox.showerror("Error", f"Error al leer checksums: {str(e)}")
            return None, None

    def calcular_hash_archivo(self, algoritmo):
        """Calcula el hash del archivo ISO"""
        try:
            self.agregar_texto(f"Calculando hash {algoritmo.upper()}...\n")
            self.agregar_texto(
                "Por favor espere, esto puede tomar varios minutos.\n")

            hash_obj = hashlib.new(algoritmo)

            with open(self.archivo_iso, 'rb') as archivo:
                while True:
                    chunk = archivo.read(8192)
                    if not chunk:
                        break
                    hash_obj.update(chunk)

            hash_calculado = hash_obj.hexdigest()
            self.agregar_texto(f"Hash calculado: {hash_calculado}\n")
            return hash_calculado

        except Exception as e:
            self.agregar_texto(f"Error al calcular hash: {str(e)}\n")
            messagebox.showerror("Error", f"Error al calcular hash: {str(e)}")
            return None


def main():
    """Función principal"""
    root = tk.Tk()
    app = VerificadorHashGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
