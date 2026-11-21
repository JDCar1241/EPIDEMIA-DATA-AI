# FLUJO DE TRABAJO GIT – EPIDEMIA DATA AI

## 1. Organización
Cada integrante debe trabajar exclusivamente en su rama asignada.

## 2. Reglas
- No trabajar directamente en `main`.
- No modificar archivos de otro integrante sin coordinación.
- Realizar commits con mensajes descriptivos.
- Subir los cambios a GitHub frecuentemente.
- No subir datasets originales, entornos virtuales ni archivos `.env`.

## 3. Flujo de trabajo

Antes de comenzar:

```bash
git checkout integrante-X-nombre
git pull origin integrante-X-nombre
```

Después de realizar cambios:

```bash
git add .
git commit -m "Descripción del cambio"
git push origin integrante-X-nombre
```

## 4. Integración
Cada integrante debe crear un Pull Request desde su rama hacia `main`.

El integrante 1 revisará:
- Archivos modificados.
- Compatibilidad con la arquitectura.
- Cumplimiento del contrato de datos.
- Pruebas y funcionamiento.
- Conflictos con otros módulos.

## 5. Rama principal
La rama `main` contendrá únicamente versiones revisadas e integradas del proyecto.

## 6. Comunicación
Todo cambio importante en nombres de columnas, estructuras, rutas o interfaces debe comunicarse al equipo.