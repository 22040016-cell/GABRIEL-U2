
"""
Gestor simple de docentes - Edificio (UTC)
Guarda en JSON, XML o YAML.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import json
import os
import xml.etree.ElementTree as ET

# Configuración

DEFAULT_JSON = "docentes.json"
DEFAULT_YAML = "docentes.yaml"
DEFAULT_XML  = "docentes.xml"

# estructura en memoria

docentes = []  # lista de dicts: {"id_empleado": "...", "nombre": "...", "especialidad": "..."}

# JSON (usa la librería estándar)
def guardar_json(path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(docentes, f, ensure_ascii=False, indent=2)

def cargar_json(path):
    global docentes
    with open(path, "r", encoding="utf-8") as f:
        docentes = json.load(f)

# XML (usando ElementTree de la stdlib)
def guardar_xml(path):
    root = ET.Element("docentes")
    for d in docentes:
        nod = ET.SubElement(root, "docente")
        ET.SubElement(nod, "id_empleado").text = str(d["id_empleado"])
        ET.SubElement(nod, "nombre").text = d["nombre"]
        ET.SubElement(nod, "especialidad").text = d["especialidad"]
    tree = ET.ElementTree(root)
    # Para guardar con encoding utf-8 y header
    tree.write(path, encoding="utf-8", xml_declaration=True)

def cargar_xml(path):
    global docentes
    tree = ET.parse(path)
    root = tree.getroot()
    temp = []
    for nodo in root.findall("docente"):
        idn = nodo.findtext("id_empleado", default="").strip()
        nombre = nodo.findtext("nombre", default="").strip()
        esp = nodo.findtext("especialidad", default="").strip()
        if idn != "":
            temp.append({"id_empleado": idn, "nombre": nombre, "especialidad": esp})
    docentes = temp

# YAML legible y  simples.
def dump_yaml_simple(data):
    lines = []
    for d in data:
        lines.append("-")
        lines.append(f"  id_empleado: \"{d['id_empleado'].replace('\"','\\\"')}\"")
        lines.append(f"  nombre: \"{d['nombre'].replace('\"','\\\"')}\"")
        lines.append(f"  especialidad: \"{d['especialidad'].replace('\"','\\\"')}\"")
    return "\n".join(lines) + ("\n" if lines else "")

def guardar_yaml(path):
    with open(path, "w", encoding="utf-8") as f:
        f.write(dump_yaml_simple(docentes))

def cargar_yaml(path):
    """
    Cargador YAML muy simple para interoperabilidad básica.
    """

    global docentes
    temp = []
    with open(path, "r", encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f]
    current = {}
    for ln in lines:
        if ln.strip() == "-":
            if current:
                temp.append(current)
            current = {}
        else:
            if ":" in ln:
                key, val = ln.split(":", 1)
                key = key.strip()
                val = val.strip()
                # quitar comillas si hay
                if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
                    val = val[1:-1]
                current[key] = val
    if current:
        temp.append(current)

    # Normalizar claves (espera id_empleado, nombre, especialidad)
    normalized = []
    for d in temp:
        if "id_empleado" in d:
            normalized.append({
                "id_empleado": d.get("id_empleado", ""),
                "nombre": d.get("nombre", ""),
                "especialidad": d.get("especialidad", "")
            })
    docentes = normalized


# Utilidades

def find_index_by_id(id_empleado):
    for i, d in enumerate(docentes):
        if str(d["id_empleado"]) == str(id_empleado):
            return i
    return None

# Funciones UI -> lógica

def agregar_docente():
    id_empleado = entry_id.get().strip()
    nombre = entry_nombre.get().strip()
    especialidad = entry_especialidad.get().strip()

    if not id_empleado or not nombre or not especialidad:
        messagebox.showwarning("Campos incompletos", "Completa todos los campos.")
        return

    if find_index_by_id(id_empleado) is not None:
        messagebox.showerror("Duplicado", f"Ya existe un docente con el número {id_empleado}.")
        return

    docentes.append({"id_empleado": id_empleado, "nombre": nombre, "especialidad": especialidad})
    actualizar_lista()
    limpiar_campos()
    messagebox.showinfo("Agregado", "Docente agregado correctamente.")

def seleccionar_evento(evt):
    sel = listbox.curselection()
    if not sel:
        return
    index = sel[0]
    d = docentes[index]
    entry_id.delete(0, tk.END)
    entry_id.insert(0, d["id_empleado"])
    entry_nombre.delete(0, tk.END)
    entry_nombre.insert(0, d["nombre"])
    entry_especialidad.delete(0, tk.END)
    entry_especialidad.insert(0, d["especialidad"])

def actualizar_docente():
    sel = listbox.curselection()
    if not sel:
        messagebox.showwarning("Selecciona", "Selecciona un docente en la lista para actualizar.")
        return
    idx = sel[0]
    id_empleado = entry_id.get().strip()
    nombre = entry_nombre.get().strip()
    especialidad = entry_especialidad.get().strip()
    if not id_empleado or not nombre or not especialidad:
        messagebox.showwarning("Campos incompletos", "Completa todos los campos.")
        return
    
    # Si cambió el id, verificar duplicado
    existing = find_index_by_id(id_empleado)
    if existing is not None and existing != idx:
        messagebox.showerror("Duplicado", "Otro docente ya usa ese número de empleado.")
        return
    docentes[idx] = {"id_empleado": id_empleado, "nombre": nombre, "especialidad": especialidad}
    actualizar_lista()
    limpiar_campos()
    messagebox.showinfo("Actualizado", "Datos actualizados correctamente.")

def eliminar_docente():
    sel = listbox.curselection()
    if not sel:
        messagebox.showwarning("Selecciona", "Selecciona un docente en la lista para eliminar.")
        return
    idx = sel[0]
    d = docentes[idx]
    if messagebox.askyesno("Confirmar", f"Eliminar a {d['nombre']} (ID {d['id_empleado']})?"):
        docentes.pop(idx)
        actualizar_lista()
        limpiar_campos()

def buscar_docente():
    q = entry_buscar.get().strip().lower()
    listbox.delete(0, tk.END)
    for d in docentes:
        if q == "" or q in d["id_empleado"].lower() or q in d["nombre"].lower() or q in d["especialidad"].lower():
            listbox.insert(tk.END, f"{d['id_empleado']}  |  {d['nombre']}  |  {d['especialidad']}")

def limpiar_campos():
    entry_id.delete(0, tk.END)
    entry_nombre.delete(0, tk.END)
    entry_especialidad.delete(0, tk.END)

def actualizar_lista():
    listbox.delete(0, tk.END)
    for d in docentes:
        listbox.insert(tk.END, f"{d['id_empleado']}  |  {d['nombre']}  |  {d['especialidad']}")

def guardar_seleccionado():
    formato = var_formato.get()
    if formato == "json":
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files","*.json")], initialfile=DEFAULT_JSON)
        if path:
            guardar_json(path)
            messagebox.showinfo("Guardado", f"Guardado en {path}")
    elif formato == "yaml":
        path = filedialog.asksaveasfilename(defaultextension=".yaml", filetypes=[("YAML files","*.yaml;*.yml")], initialfile=DEFAULT_YAML)
        if path:
            guardar_yaml(path)
            messagebox.showinfo("Guardado", f"Guardado en {path}")
    elif formato == "xml":
        path = filedialog.asksaveasfilename(defaultextension=".xml", filetypes=[("XML files","*.xml")], initialfile=DEFAULT_XML)
        if path:
            guardar_xml(path)
            messagebox.showinfo("Guardado", f"Guardado en {path}")
    else:
        messagebox.showerror("Formato", "Formato desconocido.")

def cargar_seleccionado():
    # permite al usuario elegir un archivo y carga según extensión
    path = filedialog.askopenfilename(filetypes=[("Datos (json, yaml, xml)","*.json *.yaml *.yml *.xml")])
    if not path:
        return
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".json":
            cargar_json(path)
        elif ext in (".yaml", ".yml"):
            cargar_yaml(path)
        elif ext == ".xml":
            cargar_xml(path)
        else:
            # intentar detectar por contenido: probar json, luego yaml, luego xml
            with open(path, "r", encoding="utf-8") as f:
                txt = f.read().strip()
            try:
                # intentar json
                tmp = json.loads(txt)
                # si no lanza excepción, asignar
                global docentes
                docentes = tmp
            except Exception:
                # intentar yaml simple
                try:
                    # usar cargar_yaml sobre archivo temporal
                    cargar_yaml(path)
                except Exception:
                    cargar_xml(path)
        actualizar_lista()
        messagebox.showinfo("Cargado", f"Datos cargados desde {path}")
    except Exception as e:
        messagebox.showerror("Error al cargar", f"No fue posible cargar el archivo:\n{e}")

def autosave_default():
    # Guarda automáticamente en el primer formato disponible (prefiere json, luego yaml, luego xml)
    try:
        if os.path.exists(DEFAULT_JSON):
            guardar_json(DEFAULT_JSON)
        elif os.path.exists(DEFAULT_YAML):
            guardar_yaml(DEFAULT_YAML)
        else:
            # si no existe ninguno, crear JSON por defecto
            guardar_json(DEFAULT_JSON)
    except Exception:
        pass

# Auto-carga al iniciar (prefiere JSON -> YAML -> XML)

def autoload_if_present():
    if os.path.exists(DEFAULT_JSON):
        try:
            cargar_json(DEFAULT_JSON)
            return
        except Exception:
            pass
    if os.path.exists(DEFAULT_YAML):
        try:
            cargar_yaml(DEFAULT_YAML)
            return
        except Exception:
            pass
    if os.path.exists(DEFAULT_XML):
        try:
            cargar_xml(DEFAULT_XML)
            return
        except Exception:
            pass


# Interfaz gráfica (Tkinter)

root = tk.Tk()
root.title("Gestión simple de docentes - Edificio (UTC)")
root.geometry("720x520")
root.resizable(False, False)

# Entradas
tk.Label(root, text="Número de empleado:").place(x=20, y=20)
entry_id = tk.Entry(root, width=16)
entry_id.place(x=150, y=20)

tk.Label(root, text="Nombre completo:").place(x=20, y=60)
entry_nombre = tk.Entry(root, width=50)
entry_nombre.place(x=150, y=60)

tk.Label(root, text="Especialidad:").place(x=20, y=100)
entry_especialidad = tk.Entry(root, width=50)
entry_especialidad.place(x=150, y=100)

# Botones principales
tk.Button(root, text="Agregar", width=12, command=agregar_docente).place(x=20, y=140)
tk.Button(root, text="Actualizar", width=12, command=actualizar_docente).place(x=150, y=140)
tk.Button(root, text="Eliminar", width=12, command=eliminar_docente).place(x=280, y=140)
tk.Button(root, text="Limpiar campos", width=12, command=limpiar_campos).place(x=410, y=140)

# Búsqueda
tk.Label(root, text="Buscar (ID/Nombre/Esp):").place(x=20, y=190)
entry_buscar = tk.Entry(root, width=40)
entry_buscar.place(x=170, y=190)
tk.Button(root, text="Buscar", width=10, command=buscar_docente).place(x=500, y=185)
tk.Button(root, text="Mostrar todos", width=12, command=actualizar_lista).place(x=600, y=185)

# Lista de docentes
listbox = tk.Listbox(root, width=90, height=14)
listbox.place(x=20, y=230)
listbox.bind("<<ListboxSelect>>", seleccionar_evento)

# Formato de guardado
tk.Label(root, text="Formato para guardar:").place(x=20, y=450)
var_formato = tk.StringVar(value="json")
tk.Radiobutton(root, text="JSON", variable=var_formato, value="json").place(x=150, y=450)
tk.Radiobutton(root, text="YAML", variable=var_formato, value="yaml").place(x=220, y=450)
tk.Radiobutton(root, text="XML",  variable=var_formato, value="xml").place(x=300, y=450)

tk.Button(root, text="Guardar como...", width=14, command=guardar_seleccionado).place(x=380, y=445)
tk.Button(root, text="Cargar archivo...", width=14, command=cargar_seleccionado).place(x=520, y=445)
tk.Button(root, text="Autosave por defecto", width=18, command=autosave_default).place(x=380, y=480)

# Cargar datos (si existe alguno)
autoload_if_present()
actualizar_lista()

# Run
root.mainloop()
