# bancos-logos

Listado abierto de bancos y entidades financieras habituales de España, Francia, Alemania y Reino Unido, con su código de entidad dentro del IBAN, tipo y logo.

Pensado para reconocer el banco a partir de un IBAN y mostrar su nombre y logo.

## Datos

Todo está en [`bancos.json`](bancos.json): una lista de objetos como este.

```json
{
  "id": "abanca-es",
  "nombre": "Abanca",
  "pais": "ES",
  "tipo": "banco",
  "activa": true,
  "prefijos": ["2080"],
  "marca": "abanca",
  "web": "abanca.com",
  "logo": "logos/abanca.svg"
}
```

| Campo | Contenido |
|---|---|
| `id` | Identificador único: nombre normalizado más país. |
| `nombre` | Nombre comercial. |
| `pais` | País ISO 3166-1 alfa-2 del IBAN: `ES`, `FR`, `DE` o `GB`. |
| `tipo` | `banco`, `cooperativa`, `caja_ahorros`, `neobanco`, `financiera`, `tarjeta`, `pagos`, `inversion` o `cripto`. |
| `activa` | `false` si la entidad fue absorbida o cerró; se mantiene para reconocer IBAN antiguos. |
| `prefijos` | Códigos de entidad dentro del IBAN. Lista vacía si la entidad no emite IBAN propio o usa muchos códigos. |
| `marca` | Clave de marca. Las entidades que comparten logo comparten `marca` (por ejemplo, todas las cajas regionales de Crédit Agricole). |
| `web` | Web oficial (dominio, a veces con ruta). |
| `logo` | Ruta del logo dentro del repositorio, o `null` si aún no hay. |

Un mismo banco aparece una vez por país, porque el código cambia: `n26-es` usa `1563` y `n26-de` usa `10011001`.

### Dónde está el prefijo en el IBAN

| País | Posición (tras los 4 caracteres iniciales) | Ejemplo |
|---|---|---|
| ES | 4 dígitos | ES91 **2100** 0418 4502 0005 1332 → CaixaBank |
| FR | 5 dígitos | FR76 **30004** … → BNP Paribas |
| DE | 8 dígitos (BLZ) | DE89 **10011001** … → N26 |
| GB | 4 letras | GB29 **NWBK** … → NatWest |

Un prefijo puede corresponder a varias entradas: marcas que operan con el código de su matriz (imagin y CaixaBank comparten `2100`) o bancos absorbidos.

## Logos

Los logos están en [`logos/`](logos), en SVG cuando se ha encontrado uno (Wikimedia Commons o la web del propio banco) y, si no, como icono PNG o JPG tomado de la web del banco.

Para completar los que faltan:

```sh
python3 scripts/fetch_wikimedia.py   # logos oficiales listados en scripts/wikimedia.json
python3 scripts/fetch_logos.py       # icono de la web para las marcas que sigan sin logo
```

Wikimedia limita mucho las descargas anónimas. `fetch_wikimedia.py` se detiene al recibir el límite y continúa donde lo dejó al volver a ejecutarlo.

## Contribuir

Añade o corrige la entrada en `bancos.json` y, si tienes el logo, guárdalo como `logos/<marca>.svg` (o `.png`). Los códigos de entidad se pueden comprobar en el registro del Banco de España, el de la ACPR, el Bundesbank o el directorio SWIFT.

## Aviso

Los nombres y logos son marcas de sus respectivos titulares y se incluyen solo para identificar a cada entidad. Los datos pueden contener errores: compruébalos antes de usarlos para operaciones reales.
