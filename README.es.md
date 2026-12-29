# Por dónde empezar: 61 hojas de cara limpia en ocho rollos sin leer

**Sus semillas, un puntaje para encontrar más usando solo la tomografía, y lo que 610 hojas a ciegas se perdieron en PHerc0358**

Abel Poveda y Emmanuel Nievas, Argentina. Diciembre de 2026. [English version](README.md).

Durante un mes hicimos crecer hojas en computadoras de casa y buscamos las primeras letras. **No encontramos ninguna.** Acá están las hojas por las que hoy empezaríamos, y lo que medimos en el camino.

## En resumen

- **Hay lugares fáciles de seguir, y acá están.** Un puntaje que usa solo la tomografía encontró 51 hojas entre 2.566, en ocho de diez rollos, apoyadas en una cara de papiro grande y continua. Las semillas puestas sobre ocho de esos lugares volvieron a encontrar una cara así 28 veces de 61. Las semillas al azar, 47 veces de 2.400.
- **Una cara limpia no es el texto.** En PHerc0358, donde parte del texto está publicado, medimos 553 hojas a ciegas contra una regla escrita antes. Las hojas sembradas a 10 mm o menos del texto dan puntaje alto casi el triple de veces que el resto (7 de 61 contra 19 de 492), apenas por debajo de la vara que habíamos fijado. Cinco de esas siete son limpias solo en el dorso, y ninguna está apoyada en la superficie premiada.
- **Nuestras semillas le erraron al texto.** En PHerc0358, las 610 hojas que hicimos a ciegas pasan a 3 vóxeles o menos de solo el 3,1 % de la zona que ganó un premio First Letters. Ocho hojas chicas sembradas sobre esa superficie, con el mismo programa y la misma configuración, llegan al 44,8 %.
- **El porcentaje de tinta avisa tarde.** Leídas sobre el texto, nuestras hojas coinciden con el mapa de tinta publicado (r mediano de 0,82 en ocho hojas). A 0,1 mm la coincidencia ya no está (0,06 entre 10 y 13 vóxeles), pero sigue ahí la mitad de la superficie marcada, y cuatro de las ocho hojas marcan 8 % o más.

## A qué problemas abiertos ayuda

- **Hacer crecer superficies de forma automática.** De dónde arranca una hoja depende lo que sigue (sección 2). Las 61 hojas y sus semillas marcan lugares donde la hoja quedó apoyada en una sola cara continua en al menos el 15 % de su superficie, y `clean_face.py` dice si una hoja nueva cayó en otro lugar así, usando solo la tomografía.
- **Distinguir "no hay tinta" de "todavía no la recuperamos".** La sección 3 mide, en PHerc0358, cuánto se puede alejar una hoja del texto antes de que Reader V3 lo pierda: unos 5 vóxeles (47 µm). El porcentaje de tinta muestra tarde esa pérdida.

## Qué se puede usar

| Archivo | Para qué sirve |
|---|---|
| `meshes.zip` | 61 hojas de cara limpia (51 del barrido, 10 de volver a sembrar) en formato tifxyz, más las hojas de PHerc0358 que se usan abajo, entre ellas 26 de cara limpia |
| `data/clean_face_sheets.csv` | Sus semillas y puntajes, qué lado mira al eje del rollo, y un número de lugar que comparten las hojas que están juntas |
| `data/clean_face_sweep.csv` | Semilla y puntaje de las 2.616 hojas del barrido, para que nadie tenga que volver a hacerlas |
| `code/clean_face.py` | El puntaje: entran 24 planos de tomografía, sale un porcentaje, en menos de un segundo por hoja y sin placa de video |
| `code/pherc0358_check.py` | Repite las secciones 2 y 3, y mide igual cualquier hoja propia: cuánto del texto de PHerc0358 alcanza, y cómo se compara su mapa de tinta según la distancia |
| `data/PHerc0358_blind_sheets.csv`, `code/score_vs_text.py` | Semilla, distancia al texto premiado y puntaje de cada hoja a ciegas de PHerc0358, y la prueba de la sección 4 sobre ellas |

Para probar solo unas pocas, conviene empezar por las 33 hojas cuya cara limpia mira al eje del rollo, que es donde se espera el texto. Están en 21 lugares.

## 1. Lugares donde la superficie es fácil de seguir

![Imagen de tomografía y corte de una hoja de puntaje alto y una de puntaje bajo](figures/fig3_clean_face_examples.png)

*Figura 1. Lo que ve el puntaje. **a, b,** Una hoja de PHerc0191 donde una sola cara continua, con aire adelante, cubre el 41 % de la superficie. **c, d,** Una hoja de PHerc0358 lejos del texto, donde la más grande cubre el 2,3 %. La profundidad está estirada en los cortes.*

La mayoría de nuestras hojas atraviesa papiro prensado en un solo bloque, sin aire que separe las capas. `clean_face.py` busca lo contrario. En los 24 planos de tomografía alrededor de una hoja encuentra pasos nítidos de aire a papiro, une los vecinos que están casi a la misma profundidad, e informa el pedazo unido más grande como porcentaje de la hoja. No usa ningún modelo de tinta.

![Puntaje de cada hoja del barrido, por rollo, con las hojas de control arriba](figures/fig4_sweep.png)

*Figura 2. Los puntajes altos son raros, y la mayoría está en PHerc0826. Cada punto es una hoja de 45 vueltas. Azul: el lado que mira al eje del rollo tiene 15 % o más. Naranja: solo lo tiene el dorso. Quedaron afuera cincuenta hojas con la imagen incompleta.*

Medimos siete de las ocho hojas cortas sembradas sobre el texto de PHerc0358 (sección 2; la octava se había ido de él): dan entre 19 y 35 %, y en las siete el lado limpio mira al eje. Cinco hojas a ciegas, a entre 6 y 9 mm de ahí, dan de 1 a 7 %. Fijamos el corte en 15 % antes del barrido.

**Un puntaje alto no es señal de texto.** Dice que la superficie es fácil de ubicar. Cuatro hojas sobre texto publicado de PHerc0211 dan 2, 5, 14 y 28 %, y 18 de nuestras 51 son limpias solo en el dorso. La sección 4 lo pone a prueba en PHerc0358.

Los puntajes altos sí se agrupan. En ocho de los lugares hicimos hojas nuevas desde puntos repartidos sobre la primera. De las 61 semillas que medimos, 28 dieron una hoja de 15 % o más (`data/reseeding.csv`). Esas hojas se pisan entre sí, así que hay que leerlo como "la zona limpia sigue", no como 28 hallazgos separados.

## 2. Dónde cayeron 610 hojas

![Dos mapas de la zona premiada de PHerc0358 y una curva de superficie alcanzada según la distancia](figures/fig1_coverage_PHerc0358.png)

*Figura 3. Nuestras hojas a ciegas cruzan el texto premiado en franjas angostas; las sembradas sobre él lo siguen. **a, b,** Partes de la zona premiada (contorno) que tienen una hoja nuestra a 3 o a 6 vóxeles, sobre el mapa de tinta publicado. **c,** Parte de la zona alcanzada a cada distancia, medida en perpendicular a la superficie.*

De las 610 hojas, 482 salieron de puntos al azar sobre la predicción oficial de superficie, repartidos a lo alto del rollo. Nuestro programa agregó 128 de seguimiento, al lado de hojas con marcas de tinta prometedoras. Todas se hicieron con VC3D a paso 20: 45 vueltas (unos 17 mm de lado), o 140 en 28 de ellas. Suman 2.625 cm², contando las partes que se pisan. Ninguna usó la superficie publicada, que abrimos por primera vez el 18 de diciembre.

| Distancia | 610 hojas a ciegas | 8 hojas sembradas sobre el texto |
|---|---|---|
| 3 vóxeles (28 µm) o menos | 3,1 % | 44,8 % |
| 6 vóxeles (56 µm) o menos | 5,7 % | 68,8 % |
| 16 vóxeles (150 µm) o menos | 10,4 % | 82,0 % |

Las ocho hojas salen de siete semillas tomadas de la respuesta publicada, cuatro de ellas corridas 3 u 8 vóxeles a propósito. Esto es un diagnóstico, no un método para rollos sin leer.

Lo que dice es que el programa puede seguir esta superficie si arranca sobre ella. El problema era encontrar dónde arrancar. Hacer crecer más la hoja no lo resuelve: una de 140 vueltas, desde una de esas mismas semillas, está a 2,8 vóxeles del texto en sus primeros 20 anillos y a 20,6 después del anillo 110 (medianas).

## 3. ¿Cuánto se puede correr una hoja?

![Coincidencia con el mapa de tinta publicado y superficie marcada como tinta, según la distancia al texto](figures/fig2_agreement_by_distance.png)

*Figura 4. A 0,1 mm del texto la coincidencia con el mapa publicado ya no está; buena parte de la tinta marcada, sí. **a,** r de Pearson entre nuestro mapa de Reader V3 y el publicado, según la distancia entre las dos superficies. **b,** Parte de la superficie marcada como tinta (probabilidad mayor que 0,5). Ocho hojas de seis semillas; se pisan entre sí, así que no son independientes.*

Leímos con Reader V3 ocho de las hojas sembradas, siete cortas y una larga, y comparamos cada una, punto por punto, con el mapa que publicó The Greek Library Team. Sobre la superficie de ellos, nuestra cadena devuelve su mapa (r = 0,94).

Sobre el texto, la coincidencia mediana es r = 0,82, con mucha diferencia entre hojas (de 0,57 a 0,92). Aguanta hasta unos 5 vóxeles, baja a 0,46 entre 6 y 8 (56 a 75 µm) y ya no está entre 10 y 13 (0,06). El porcentaje de tinta baja más tarde y menos: entre 10 y 13 vóxeles la hoja mediana todavía marca el 6 % de su superficie, contra el 12 % sobre el texto.

Por eso un porcentaje de aspecto normal no prueba que la hoja esté sobre el texto. En los diez rollos sin leer, Reader V3 marcó al menos 5 % de la superficie, en uno de los dos órdenes, en 1.811 de las 4.827 hojas que leímos (38 %). No encontramos letras en ninguna.

[offset-sweep](https://github.com/LynnHenry/offset-sweep) midió el mismo efecto corriendo las capas de superficies ya trazadas en PHerc0841 y PHerc1447. Acá aparece con errores de trazado de verdad, en un tercer rollo.

## 4. ¿El puntaje apunta al texto?

![Puntaje de cara limpia de las hojas a ciegas de PHerc0358 según la distancia de su semilla al texto premiado](figures/fig5_score_vs_text.png)

*Figura 5. Cerca del texto premiado, la mayoría de los puntajes altos son dorsos. **a,** Puntaje de 553 hojas a ciegas según la distancia de su semilla a la zona premiada. **b,** Proporción de hojas con 15 % o más entre las semillas cercanas y las lejanas, con intervalos del 95 %.*

PHerc0358 es el único rollo donde lo podemos comprobar. Después de una primera versión de este informe medimos sus hojas a ciegas: las 582 de 45 vueltas o menos, porque el puntaje está armado para ese tamaño. Primero escribimos la regla. El puntaje *apunta al texto* si las hojas cuya semilla está a 10 mm o menos de la zona premiada llegan a 15 % con una frecuencia de al menos el triple que el resto, y si al mezclar las distancias dentro de franjas de altura salen tantas hojas altas cercanas menos de una vez en 100. *No apunta* si la relación es menor que 1,5. En el medio, no lo podemos decir.

No lo podemos decir. 553 hojas dieron puntaje (23 imágenes quedaron incompletas, y 6 hojas que dejaron de crecer antes tienen otro tamaño). Las ocho que habíamos medido antes repitieron su valor hasta el segundo decimal.

| De la semilla a la zona premiada | Hojas | Con 15 % o más | Limpias del lado del eje | Solo en el dorso | Lado sin definir |
|---|---|---|---|---|---|
| 10 mm o menos | 61 | 7 (11,5 %) | 1 | 5 | 1 |
| Más lejos | 492 | 19 (3,9 %) | 13 | 4 | 2 |

La relación es 2,97 (intervalo del 95 %: de 1,3 a 6,8), un pelo por debajo de la vara. La mezcla queda lejos: p = 0,20 a 0,46 con franjas de 5 a 20 mm, y nunca por debajo de 0,01. No habíamos fijado el tamaño de las franjas. La cuenta, además, está inclinada a favor de la idea: las ocho hojas medidas antes de escribir la regla están todas cerca del texto, y dos de ellas son altas. Sin ellas la relación es 2,4 (de 0,95 a 6,3).

Separar por lado no estaba en la regla, y dice más. De las siete hojas altas cercanas al texto, cinco son limpias solo en el dorso. Lejos, 13 de 19 son limpias del lado que mira al eje. Ninguna de las 26 está apoyada en la superficie premiada. Las dos que más se acercan corren paralelas a ella, 0,4 y 0,7 mm más lejos del eje del rollo, a lo largo del 21 % y el 49 % de la zona premiada.

Las hojas sembradas sobre el texto dan entre 19 y 35 % (sección 1), así que la cara del texto es una cara limpia. Pero el puntaje no llevó hasta ella a las hojas a ciegas: cerca del texto encontró otras caras. De este rollo hay publicados solo 3,94 cm², así que no podemos decir sobre qué están apoyadas las 19 lejanas.

`code/score_vs_text.py` repite estos números y muestra otras formas de contar.

## 5. La lectura

Dos personas leyeron 42 hojas a ciegas, en las cuatro rondas que completaron las dos, con reglas fijadas antes: 8 sobre texto publicado, 8 sin texto (dorsos, o superficies corridas fuera del texto) y 26 de los rollos sin leer. Algunos controles aparecieron dos veces. Una hoja contaba solo si los dos lectores decían "letras" y sus marcas coincidían a 0,5 mm o menos: dos coincidencias en las dos primeras rondas; una, o un renglón que coincidiera, en las dos últimas. Ninguna hoja sin leer lo logró. La que estuvo más cerca, en PHerc1203, tuvo una coincidencia donde hacían falta dos, y un señuelo de la misma ronda también tuvo una.

Es una evidencia débil de que no haya nada. En las dos últimas rondas tampoco pasó ninguna de las cuatro hojas sobre texto conocido, y uno de los lectores dijo "letras" en 4 de las 8 hojas sin texto. Con esta prueba no podemos certificar letras ni decir que esos lugares están en blanco.

## 6. Lo que no probamos

- **Si las 61 hojas están sobre texto.** La sección 4 es una sola prueba, en un solo rollo, contra 3,94 cm² de texto publicado. Muestra que un puntaje alto cerca del texto puede estar en el dorso de una capa, o en otra capa. No puede decir sobre qué están apoyadas las hojas de los rollos sin leer.
- Las secciones 2 a 4 se apoyan en un solo rollo, y las hojas de la figura 4 se pisan entre sí.
- El 2,0 % de puntajes altos describe las hojas que nuestro programa todavía no había leído, no los rollos en general, y 30 de los 47 aciertos al azar están en PHerc0826.
- Los puntajes cambian un poco entre computadoras. Armamos la imagen de seis hojas en una segunda máquina: cinco cambiaron 0,3 puntos o menos, y una, 2,8. Cambian más entre dos hojas hechas desde la misma semilla: 33 semillas de PHerc0358 se hicieron dos veces, y sus dos puntajes difieren en 0,6 puntos en la mediana y en 5,5 como máximo.
- El puntaje cuenta dos veces un rayo que encuentra la misma cara a dos alturas. Contando cada rayo una sola vez (`covered_pct`) baja 0,06 puntos en la mediana, y 0,77 como máximo, en las 31 imágenes que guardamos. Tres hojas que están entre 15,4 y 15,7 % podrían quedar así por debajo de la línea: dos de las 61 y una de PHerc0358.
- Los umbrales de `clean_face.py` se eligieron en PHerc0358 (9,362 µm) y se usaron sin cambios en los volúmenes de 8,64 µm.

## Repetir las cuentas

```
git clone https://github.com/l-pommeret/PHerc0358-first-letters
unzip meshes.zip
pip install -r requirements.txt
python code/pherc0358_check.py --truth PHerc0358-first-letters   # secciones 2 y 3, cerca de un minuto
python code/clean_face.py sample/PHerc0191_24planes.npz          # tiene que dar: largest_pct 69.89, direction -1
python code/score_vs_text.py                                     # sección 4, un segundo
```

Para probar una hoja propia contra el texto de PHerc0358 se agrega `--sheet mi_hoja.tifxyz`. Para sacarle el puntaje, hay que armar 24 planos a su alrededor (`vc_render_tifxyz` con `--num-slices 24 --slice-step 1 --scale 1`) y pasárselos a `clean_face.py` como carpeta de TIFF o como un arreglo de forma (24, H, W). Las columnas de cada tabla están explicadas, en inglés, en [data/README.md](data/README.md).

## Sobre qué está hecho

- Tomografías y predicciones de superficie: *Vesuvius Challenge - CT Scans of Herculaneum Papyri* (Angelotti, Parsons, Johnson, Dal Prà, Rudolph, Tafforeau, Mirone, Henderson, Schilling, McDonald, Josey, Nader, Parker, Seales), CC BY-NC 4.0.
- Superficie del texto de PHerc0358, zona premiada y mapas de tinta: The Greek Library Team, [PHerc0358-first-letters](https://github.com/l-pommeret/PHerc0358-first-letters).
- Trazado, imagen y lectura de tinta: VC3D y [villa](https://github.com/ScrollPrize/villa). Modelo de tinta: [Reader V3](https://huggingface.co/domenicor046/reader-v3), de Domenico Russo.
- Ejes de los rollos: datos abiertos del Vesuvius Challenge (PHerc0125, 0826), [herculaneum-umbilici](https://github.com/AlexeyDrobkovStrikesBack/herculaneum-umbilici), de Alexey Drobkov, y el catálogo [vesuvius-center-lines](https://huggingface.co/datasets/SharpMeow/vesuvius-center-lines) (PHerc0175A).
- Parientes cercanos: [first-letters-field-notes](https://github.com/cabbry/first-letters-field-notes), otro mes sin letras, con una herramienta para clasificar lecturas de tinta, y [first-light-pherc0826](https://github.com/millerandmuller/first-light-pherc0826), una búsqueda documentada en PHerc0826.

## Cómo se hizo

Nosotros manejamos las computadoras (una notebook para juegos, dos PC de escritorio y tres placas de minería CMP 70HX), tomamos las decisiones e hicimos las lecturas a ciegas. El código, las mediciones y la mayor parte de este texto los escribieron asistentes de IA (Claude y GPT) bajo nuestra dirección, revisándose las cuentas entre sí. Las secciones 1 a 3 se calcularon de nuevo para este informe, a partir de las hojas, los mapas y los registros guardados. La sección 4 se midió el 28 y el 29 de diciembre en una sola notebook, después de una primera versión de este informe, con la regla escrita antes de correr la prueba. La tabla de volver a sembrar y la sección 5 salen de nuestro cuaderno de trabajo; volvimos a medir diez de esas hojas y las diez coincidieron.

## Licencia

Código: MIT. Mallas, mapas de tinta, muestra de tomografía, figuras y tablas: CC BY-NC 4.0, la licencia de los escaneos de los que salen.
