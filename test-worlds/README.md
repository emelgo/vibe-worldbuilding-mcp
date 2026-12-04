# Carpeta de mundos de prueba

Esta carpeta contiene entornos de prueba aislados para el sistema vibe-worldbuilding.

## Estructura

- **unit/**: mundos de prueba para validar funciones concretas
- **integration/**: escenarios de prueba de extremo a extremo
- **performance/**: pruebas de carga y de rendimiento

## Uso

Los tests crean y limpian los mundos de prueba automáticamente. Git ignora esta carpeta para que no se suban artefactos de prueba.

## Pruebas manuales

Puedes crear aquí mundos de prueba a mano durante el desarrollo:

```bash
# Ejecutar los tests en esta carpeta
python ../test_e2e_simple.py --base-dir ./test-worlds --verbose --cleanup

# Crear un mundo de desarrollo
python -c "
import sys; sys.path.insert(0, '..')
from vibe_worldbuilding.tools.world import handle_world_tool
import asyncio
result = asyncio.run(handle_world_tool('instantiate_world', {
    'world_name': 'dev-test',
    'world_content': '# Mundo de desarrollo\n\nUn mundo para pruebas manuales.',
    'base_directory': './test-worlds'
}))
print(result[0].text)
"
```

## Limpieza

Para borrar todos los mundos de prueba:
```bash
rm -rf test-worlds/*/
```
