<div class="cover">
	<h1>Similitud entre textos</h1>
	<p>Mario Orviz Viesca - UO295180</p>
</div>

- [[#Introducción|Introducción]]
- [[#Conceptos generales|Conceptos generales]]
- [[#Funcionalidad|Funcionalidad]]
	- [[#Funcionalidad#Carga del corpus|Carga del corpus]]
	- [[#Funcionalidad#Carga de consultas|Carga de consultas]]
	- [[#Funcionalidad#Preprocesamiento de textos|Preprocesamiento de textos]]
	- [[#Funcionalidad#Cálculo de coeficientes de similitud|Cálculo de coeficientes de similitud]]
	- [[#Funcionalidad#Ranking de resultados|Ranking de resultados]]
	- [[#Funcionalidad#Generación de archivos JSON|Generación de archivos JSON]]
- [[#Entrega|Entrega]]


## Introducción

La práctica propuesta para este ejercicio es el desarrollo de un sistema de evaluación de similitudes entre textos. Para ello, se aporta un script en `main.py` que  procesa y evalúa la colección `Cranfield`. Los archivos de esta colección son `cran-1400.txt`, el cual se corresponde con el corpus y `cran-queries.txt`, las cuales son las consultas. 

>[!important]
>Los ficheros `cran-1400.txt` y `cran-queries.txt` deben situarse en el mismo directorio que `main.py`

## Conceptos generales

Esta práctica se basa en el cálculo de distancias entre vectores. La idea principal es transformar los textos en vectores que puedan ser comparados entre si. Para ello, usamos la frecuencia de los términos que aparecen en ellos, tanto absoluta como relativa. Para ello, se aportan dos archivos auxiliares, `similitud_textos.py` que calcula distancias entre vectores con frecuencias absolutas y `similitud-tf.py` que calcula distancias entre vectores normalizados.
Para conseguir estos vectores, se requiere un preprocesamiento del texto. Para ello se usa la librería `TextBlob`, la cual es la encargada de eliminar `stop-words`, tokenizar el texto y aplicar `stemming` o lematización, en función de lo indicado mediante un parámetro se preprocesarán los textos de una forma u otra. 

## Funcionalidad

En esta sección se describen las funciones principales del script encargado de **cargar, procesar y evaluar consultas** sobre un corpus textual, calculando **medidas de similitud** entre consultas y documentos mediante estrategias basadas en frecuencia y en conjuntos de términos.

### Carga del corpus

La función `load_corpus` lee un archivo de texto en formato TSV cuyas líneas contienen un identificador y el texto correspondiente, separados por tabulador.  
Devuelve un diccionario donde las claves son los identificadores y los valores son los textos asociados.  
Este corpus constituye la base sobre la cual se calculan las similitudes contra las consultas.

### Carga de consultas

La función `load_queries` procesa un archivo de consultas en formato similar al corpus, pero tomando únicamente los dos primeros tokens del identificador original para crear la clave final.  
El resultado es un diccionario que mapea identificadores de consulta con su texto sin procesar.

### Preprocesamiento de textos

Las funciones `process_corpus` y `process_queries` ejecutan una etapa de preprocesamiento común sobre corpus y consultas respectivamente.  
Internamente invocan `process_text`, que realiza:

- **Tokenización** y conversión a minúsculas  
- **Filtrado de *stopwords***  
- **Lematización y *stemming*** por palabra

Cada texto se representa como un diccionario con su forma original, sus tokens filtrados, sus lemas y sus raíces (*stems*).  
Este procesamiento unificado permite comparar variantes normalizadas de textos.

### Cálculo de coeficientes de similitud

Las funciones `compare_query_with_text` y `calculate_coefficients` calculan los coeficientes de similitud **Dice**, **Jaccard**, **Cosine** y **Overlap** entre una consulta y un texto del corpus.  
Los coeficientes pueden computarse según dos estrategias:

- `"tf"` → pondera por **frecuencia relativa** de términos  
- `"set"` → pondera por **frecuencia absoluta** de términos   

La selección de funciones concretas depende del parámetro `strategy` y se obtiene mediante `getStrategies`.

### Ranking de resultados

La función `obtain_ranking_for_query` genera, para una consulta dada, un ranking de similitud de **todos** los textos del corpus, calculado con ambas estrategias (`tf`, `set`) y los cuatro coeficientes.  
Cada ranking se ordena de forma descendente y se muestran por consola los primeros 10 resultados para cada medida.  
Finalmente se devuelve un diccionario estructurado por estrategia y coeficiente.

### Generación de archivos JSON

Tras ejecutar los rankings para todas las consultas, el script crea un directorio `out` y guarda para cada consulta un archivo `.json` que contiene únicamente el **top-10** de cada ranking por coeficiente y estrategia.  
Estos archivos constituyen la salida principal del proceso de evaluación.

## Entrega

En esta entrega se incluye los 3 scripts de python, `main.py`, `similitud_textos.py` y `similitud_tf.py`. Para probar el programa, deben estar presentes en el mismo directorio, y además deben a aparecer los archivos de la colección (`cran-1400.txt` y `cran-queries.txt`). El directorio `out/` también se incluye en la entrega, ya que contiene los resultados de una ejecución previa. Si se ejecuta otra vez el programa, este directorio desaparecerá y se generará otra vez.