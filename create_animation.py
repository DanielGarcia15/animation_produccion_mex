import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation, PillowWriter
import textwrap
import re

df_prod = pd.read_csv('./docs/data_produccion.csv', encoding='utf-16-le', skiprows=4, skipfooter=3, engine='python')
# para limpiar nombres columnas y quedarnos sólo con la actividad económica
df_prod.columns = [re.sub(r'[\d-]','',col.split('>')[-1].strip('/f1 ')).lstrip() for col in df_prod.columns]

# dataframe con tasas de crecimiento porcentual anual
df_prod_pct_ch = df_prod.iloc[:,:2].join(df_prod.iloc[:,2:].pct_change()*100)


# Parámetros
n_start = 1 # fila 0 son NAs
n_end = 21 
# a partir de tercer columna porque la primera son años y la seguna son totales
lst_actividades = df_prod_pct_ch.columns[2:-1] 

# colores (uno distinto por barra)
cmap = plt.get_cmap('tab20')
num = len(lst_actividades)
colors = [cmap(i % cmap.N) for i in range(num)]

# eje x para las barras
x = np.arange(num)

# figura y eje principal
fig, ax = plt.subplots(figsize=(13,6))

plt.title(label = 'Tasas de crecimiento anual de la producción en México, por actividad económica', 
          fontdict = dict(fontsize=16),
          x = 0.85)
plt.ylabel('Tasa de crecimiento (%)')


# datos iniciales (fila n_start)
vals0 = df_prod_pct_ch.loc[n_start, lst_actividades].values

# crear las barras del primer cuadro de la animación
bars = ax.bar(x, vals0, color=colors)

# quitar etiquetas del eje x
ax.set_xticks([])

max_val = np.max(np.array(np.abs(np.floor(np.min(df_prod_pct_ch[1:].iloc[:,2:].values))),
                 np.ceil(np.max(df_prod_pct_ch[1:].iloc[:,2:].values))))

# límites fijos del eje y al rededor de 0
ax.set_ylim(-1*max_val, 1*max_val)

# texto del periodo 
text_period = ax.text(0.98, 0.95, str(df_prod_pct_ch.loc[n_start, 'Periodos']),
                      transform=ax.transAxes, fontsize=13,
                      ha='right', va='top',
                      bbox=dict(boxstyle="round,pad=0.3", fc="white"))

#wrapped labels
#parámetros de la leyenda a ajustar
leg_width = 2.5
leg_fontsize = 12

dpi = fig.dpi
#aproximar ancho de un caracter en pixeles
approx_char_px = 7.0
max_chars = int(leg_width * dpi /(approx_char_px))
if max_chars < 20:
    max_chars = 20

wrapped_labels = [textwrap.fill(lbl, width=max_chars) for lbl in lst_actividades]

# leyenda 
patches = [mpatches.Patch(color=colors[i], label=wrapped_labels[i]) for i in range(num)]
leg = ax.legend(handles=patches, loc='upper left', bbox_to_anchor=(1.01, 1),
                borderaxespad=0., frameon=True, fontsize=9, title='Actividades')
leg.get_frame().set_linewidth(0.5)
leg.get_frame().set_edgecolor('0.8')
leg.get_frame().set_facecolor('white')

# ajustar espacio para que la leyenda quepa
plt.subplots_adjust(right=0.55)

# función de actualización
def update(frame_n):

    vals = df_prod_pct_ch.loc[frame_n, lst_actividades].astype(float).values
    # actualizar alturas de las barras
    for rect, h in zip(bars, vals):
        rect.set_height(h)

    # actualizar texto del periodo
    text_period.set_text(str(df_prod_pct_ch.loc[frame_n, 'Periodos']))

# crear la animación
ani = FuncAnimation(
    fig,
    update,
    frames=range(n_start, n_end + 1),
    interval = 1000
)

# Guardar como GIF
ani.save("produccion_animacion.gif", writer=PillowWriter(fps=1))

# mostrar en recuadro pop-up de matplotlib
plt.show()
