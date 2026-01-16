import streamlit as st
import pandas as pd
import sqlite3

#Conexion a la base de datos
def get_conexion():
    return sqlite3.connect('productos.db')

#Verifica estado de la conexion
if "login" not in st.session_state:
    st.session_state.login = False

#Login
if not st.session_state.login:
    st.title("Bienvenido!")
    st.title("Iniciar Sesion")
    
    #Config de los input para el usuario y contrasenia
    user = st.text_input("Usuario")
    password = st.text_input("Contraseña", type='password')

    if st.button("Ingresar"):
        #Establece un cursor para poder realizar consultas a la db
        conexion = get_conexion()
        cursor = conexion.cursor()

        #Consulta para verificar si coinciden
        cursor.execute("""
            SELECT * FROM usuarios
            WHERE username = ? AND 
            password = ?
        """, (user, password))

        usuario = cursor.fetchone()
        conexion.close()

        #Accion si esta bien o no el usuario y la contrasenia
        if usuario:
            st.session_state.login = True
            st.success("Iniciando Sesion")
            st.rerun()
        else:
            st.error("Usuario y contraseña incorrectos")
    
    st.stop()

#Logout
st.sidebar.success("Sesion Iniciada")

if st.sidebar.button("Cerrar Sesion"):
    st.session_state.login = False
    st.rerun()

#Carga de datos
@st.cache_data
def cargar_datos():
    return pd.read_csv("catalogo.csv")

df = cargar_datos()

st.subheader("Catalogo de productos")
st.dataframe(df)

#Filtros
st.sidebar.header("Filtros")
#Por categoria
categorias = df['tipo'].unique()
categoria_selec = st.sidebar.selectbox(
    "Elegir Categoria",
    options=["Todas"] + list(categorias)
)
#Por precio
precio_min, precio_max = st.sidebar.slider(
    "Rango de Precios",
    float(df['precio'].min()),
    float(df['precio'].max()),
    (float(df['precio'].min()), float(df['precio'].max()))
)

#Copia para filtrar
df_filtrado = df.copy()

#Muestra de resultados
if categoria_selec == "Todas":
    df_filtrado = df_filtrado[(df_filtrado['precio'] >= precio_min) & (df_filtrado['precio'] <= precio_max)]

if categoria_selec != "Todas":
    df_filtrado = df_filtrado[df_filtrado['tipo'] == categoria_selec]

    df_filtrado = df_filtrado[(df_filtrado['precio'] >= precio_min) & (df_filtrado['precio'] <= precio_max)]

st.subheader("Productos Filtrados")
st.dataframe(df_filtrado)

#Metricas
st.subheader("Metricas")

producto_caro = df.loc[df['precio'].idxmax()]
producto_barato = df.loc[df['precio'].idxmin()]
precio_promedio = df['precio'].mean()
cantidad_total = df['cantidad'].sum()

#Creacion y definicion de las columnas
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Producto mas caro",
    producto_caro["nombre"],
    f"${producto_caro['precio']}"
)

col2.metric(
    "Producto mas barato",
    producto_barato["nombre"],
    f"${producto_barato['precio']}"
)

col3.metric("Promdio de los precios", f"${precio_promedio:.2f}")

col4.metric("Stock Total", cantidad_total)