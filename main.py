import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
import time
import sys
import json
import os

# CONFIGURACIÓN Y PERSISTENCIA 
ARCHIVO_CONFIG = "config_salud.json"
recordatorio = ""
inicio = ""
tomas = ""

def guardar_config(datos):
    with open(ARCHIVO_CONFIG, "w") as f:
        json.dump(datos, f, indent=4)

def cargar_config():
    if os.path.exists(ARCHIVO_CONFIG):
        with open(ARCHIVO_CONFIG, "r") as f:
            return json.load(f)
    return None

def validar_hora(hora_str):
    try:
        return datetime.strptime(hora_str, "%H:%M")
    except ValueError:
        return None

def calcular_horarios(hora_inicio_dt, cantidad_tomas):
    intervalo = 24 / cantidad_tomas
    horarios = []
    for i in range(cantidad_tomas):
        nueva_hora = hora_inicio_dt + timedelta(hours=i * intervalo)
        horarios.append(nueva_hora.strftime("%H:%M"))
    return horarios

def mostrar_alerta(mensaje):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showinfo("RECORDATORIO MÉDICO", mensaje)
    root.destroy()

def ejecutar_monitor(horarios, recordatorio):
    print(f"Monitor activo. Próximas alertas a las: {horarios}")
    while True:
        ahora = datetime.now().strftime("%H:%M")
        if ahora in horarios:
            mostrar_alerta(f"Es momento de: {recordatorio}\nHora actual: {ahora}")
            time.sleep(61)
        time.sleep(20)

def obtener_datos_gui():
    config_previa = cargar_config()
    
    def guardar():
        global recordatorio, inicio, tomas
        datos = {
            "recordatorio": entry_rec.get(),
            "inicio": entry_ini.get(),
            "tomas": entry_tomas.get()
        }
        guardar_config(datos)
        recordatorio, inicio, tomas = datos["recordatorio"], datos["inicio"], datos["tomas"]
        root_input.destroy()

    root_input = tk.Tk()
    root_input.title("HealthSync Setup")
    root_input.geometry("300x300")

    tk.Label(root_input, text="¿Qué recordar?").pack(pady=5)
    entry_rec = tk.Entry(root_input)
    entry_rec.insert(0, config_previa["recordatorio"] if config_previa else "Paracetamol")
    entry_rec.pack()

    tk.Label(root_input, text="Hora inicio (HH:MM)").pack(pady=5)
    entry_ini = tk.Entry(root_input)
    entry_ini.insert(0, config_previa["inicio"] if config_previa else "08:00")
    entry_ini.pack()

    tk.Label(root_input, text="Tomas diarias").pack(pady=5)
    entry_tomas = tk.Entry(root_input)
    entry_tomas.insert(0, config_previa["tomas"] if config_previa else "3")
    entry_tomas.pack()

    tk.Button(root_input, text="Iniciar Monitor", command=guardar, bg="green", fg="white").pack(pady=20)
    root_input.mainloop()

if __name__ == "__main__":
    obtener_datos_gui()
    
    hora_valida = validar_hora(inicio)
    if not hora_valida:
        messagebox.showerror("Error", "Formato de hora inválido.")
        sys.exit()

    try:
        tomas_int = int(tomas)
        lista_horarios = calcular_horarios(hora_valida, tomas_int)
        ejecutar_monitor(lista_horarios, recordatorio)
    except Exception as e:
        messagebox.showerror("Error", f"Fallo crítico: {e}")