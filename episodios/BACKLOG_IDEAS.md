# Backlog de ideas — CodeStage

Ideas pendientes de errores reales en SQL / BI que dan un resultado creíble pero falso sin lanzar error:

1. **`GROUP BY` sin `DISTINCT` al contar clientes únicos en varios meses / planes**
   - Gancho: sumar `COUNT(DISTINCT cliente_id)` mensual vuelve a contar al mismo cliente.
   - Corrección: calcular `COUNT(DISTINCT cliente_id)` sobre todo el período.

2. **División entera en SQL (`a / b` devuelve `0`)**
   - Gancho: la tasa de conversión real es 45%, pero SQL devuelve `0%`.
   - Corrección: multiplicar por `1.0` o usar `CAST(a AS REAL) / b`.

3. **`UNION` vs `UNION ALL` que borra registros duplicados válidos**
   - Gancho: dos recargas idénticas sin `id` desaparecen al consolidar canales con `UNION`.
   - Corrección: usar `UNION ALL` cuando no corresponde deduplicar.

4. **`OR` sin paréntesis combinado con `AND`**
   - Gancho: `AND` tiene mayor precedencia que `OR` y se cuelan filas de otras regiones/estados.
   - Corrección: envolver las opciones del `OR` entre paréntesis (o usar `IN`).
