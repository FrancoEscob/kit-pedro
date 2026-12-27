# Marcas

Una carpeta por marca o cuenta. La usan todas las skills de formato. **Sumar una marca es sumar una carpeta**: ninguna skill se toca.

```
marcas/
  LEEME.md
  secundaria/              @pedrobuerbaum.business
  principal/               @pedrobuerbaum
  escala/                  Escala
    marca.md               quién habla, colores, letras, logo, fotos, qué está prohibido
    carruseles.md          cómo se hace un carrusel de esta marca
    historias.md           cómo se hace una historia de esta marca
    estilos/               sus estilos de carrusel, cada uno con láminas de muestra
    logo/                  los archivos del logo
    letras/                las letras propias, si no están en la lista común
    fotos/                 las fotos, con fotos.json: quién sale, de dónde y con qué permiso
    ejemplos/              lo aprobado, para mirar
```

- **`marca.md` empieza con un bloque ```json que leen los programas**: `cuenta`, `nombre`, `usuario`, `habla`, `letras`, `colores`, `papeles` (fondo, tinta, suave, acento y línea para claro, oscuro y color), `css` (cómo es su titular), `logo` y `estilos_carrusel`. Con eso, las mismas composiciones salen en la marca que toque.
- **Lo de un formato va en su archivo.** Si vale para todos los formatos, va en `marca.md`.
- **Cada formato nuevo** (LinkedIn, newsletter, miniaturas) suma su archivo en cada marca que lo use.
- **Si a una marca le falta el archivo del formato que se pide, no se hace nada:** se pide. No se usa el de otra marca.

## `fotos/fotos.json`

Una lista. Cada foto lleva:

| Campo | Qué es |
|---|---|
| `archivo` | Nombre dentro de `fotos/` |
| `quien` | Quién sale. Vacío si no sale nadie |
| `se_ve` | Qué está haciendo y con qué cara |
| `de` | De qué vídeo y minuto, o quién la mandó y cuándo |
| `permiso` | `publico`, `autorizado`, `preguntar` o `nunca` |
| `cara` | Dónde está la cara: `[izquierda, arriba, ancho, alto]`, de 0 a 1. Nada escrito la pisa |
| `boca` | `cerrada`, `sonríe` o `hablando`. **Una foto fija no usa una `hablando`** |

Una marca puede usar las fotos de otra: su `fotos.json` apunta a `../../secundaria/fotos/…`, con el permiso para su cuenta.

Si es `autorizado`: `autorizado_por`, `fecha`, `cuentas` y, si vence, `hasta`.
