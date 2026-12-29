-- TODO 11: cambia items y sus columnas por una tabla de tu dominio.
-- Mantén un COMMENT ON para la tabla y para cada columna.
CREATE TABLE items (
    id   integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text    NOT NULL
);

COMMENT ON TABLE  items      IS 'Qué guarda la tabla';
COMMENT ON COLUMN items.id   IS 'Identificador generado por la base';
COMMENT ON COLUMN items.name IS 'Qué guarda la columna';

INSERT INTO items (name) VALUES
    ('Primer registro'),
    ('Segundo registro');
