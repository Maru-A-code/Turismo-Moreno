-- data/sql/02_seed.sql
-- Carga inicial de zonas, distancias y lugares de Moreno

BEGIN;

INSERT INTO zones (name) VALUES
    ('Centro'),
    ('Paso del Rey'),
    ('La Reja / Los Robles'),
    ('Francisco Álvarez'),
    ('Trujui')
ON CONFLICT (name) DO NOTHING;

INSERT INTO zone_distances (origin_zone_id, destination_zone_id, distance_km)
SELECT o.zone_id, d.zone_id, v.distance_km
FROM (VALUES
    ('Centro', 'Centro', 1.50),
    ('Centro', 'Paso del Rey', 3.50),
    ('Centro', 'La Reja / Los Robles', 9.50),
    ('Centro', 'Francisco Álvarez', 8.00),
    ('Centro', 'Trujui', 7.50),
    ('Paso del Rey', 'Paso del Rey', 1.50),
    ('Paso del Rey', 'La Reja / Los Robles', 12.00),
    ('Paso del Rey', 'Francisco Álvarez', 11.00),
    ('Paso del Rey', 'Trujui', 9.00),
    ('La Reja / Los Robles', 'La Reja / Los Robles', 2.00),
    ('La Reja / Los Robles', 'Francisco Álvarez', 5.50),
    ('La Reja / Los Robles', 'Trujui', 14.00),
    ('Francisco Álvarez', 'Francisco Álvarez', 2.00),
    ('Francisco Álvarez', 'Trujui', 12.50),
    ('Trujui', 'Trujui', 2.00)
) AS v(origin_name, dest_name, distance_km)
JOIN zones o ON o.name = v.origin_name
JOIN zones d ON d.name = v.dest_name
ON CONFLICT (origin_zone_id, destination_zone_id) DO NOTHING;

INSERT INTO places (place_id, name, zone_id, category, price_per_person, description, buses, maps_url, photo_key)
SELECT
    p.place_id,
    p.name,
    z.zone_id,
    p.category,
    p.price_per_person,
    p.description,
    p.buses,
    p.maps_url,
    p.photo_key
FROM (VALUES
    ('dique-roggero', 'Dique Ing. Roggero', 'La Reja / Los Robles', 'plaza', 0,
     'Vista panorámica al espejo de agua, senderos costeros y espacio ideal para mate y fotografía.',
     'La Perlita Ramal 26 / Ramal 35',
     'https://www.google.com/maps/place/?q=place_id:ChIJLTAp8xGTvJURf_ddR87UitA',
     'dique-roggero'),
    ('reserva-los-robles', 'Reserva Natural Municipal Los Robles', 'La Reja / Los Robles', 'plaza', 1000,
     'Bosque protegido con senderos interpretativos, sector de parrillas, laguna y avistaje de aves.',
     'La Perlita Ramal 26 (Estación Moreno - Los Robles)',
     'https://www.google.com/maps/place/?q=place_id:ChIJJRCwGKGTvJURcFbDI-bG0qk',
     'los-robles'),
    ('plaza-mariano-moreno', 'Plaza Mariano Moreno', 'Centro', 'plaza', 0,
     'Corazón histórico del distrito frente a la Catedral Nuestra Señora del Rosario y ferias artesanales.',
     'Todas las líneas de La Perlita (Estación Moreno)',
     'https://www.google.com/maps/place/?q=place_id:ChIJ3YghjFaUvJURl0IJAzMHXV8',
     'plaza-moreno'),
    ('plaza-bujan', 'Plaza Dr. Buján', 'Paso del Rey', 'plaza', 0,
     'Amplio espacio verde sobre Ruta 7 con anfiteatro, arboleda, pista de salud y eventos culturales.',
     'La Perlita Ramales por Ruta 7 / Línea 501',
     'https://www.google.com/maps/place/?q=place_id:ChIJA7hAuwiVvJURs2tD1n59tc0',
     'plaza-bujan'),
    ('museo-molina-campos', 'Museo Florencio Molina Campos', 'La Reja / Los Robles', 'museo', 2000,
     'Obras originales, objetos personales y legado gauchesco del célebre pintor argentino en La Reja.',
     'La Perlita Ramal 1 / Ramal 26',
     'https://www.google.com/maps/place/?q=place_id:ChIJRcGEyEiUvJURrvBzBG8jIp4',
     'museo-molina-campos'),
    ('museo-bellas-artes', 'Museo Municipal de Bellas Artes Manuel Belgrano', 'Centro', 'museo', 0,
     'Muestras permanentes y temporarias de artistas locales y regionales en pleno centro de Moreno.',
     'La Perlita (a 4 cuadras de Estación Moreno)',
     'https://www.google.com/maps/search/?api=1&query=Museo+Municipal+de+Bellas+Artes+Manuel+Belgrano+Moreno',
     'museo-bellas-artes'),
    ('museo-alcorta', 'Museo y Archivo Histórico Amancio Alcorta', 'Paso del Rey', 'museo', 0,
     'Antigua estancia histórica junto al Río Reconquista que conserva la memoria fundacional de Moreno.',
     'La Perlita Ramal Paso del Rey / Colectivo 501',
     'https://www.google.com/maps/place/?q=place_id:ChIJZ-engQGVvJURE1xW-RDaBKs',
     'museo-alcorta'),
    ('teatro-marechal', 'Teatro Municipal Leopoldo Marechal', 'Centro', 'museo', 1500,
     'Sala cultural emblemática con obras teatrales, conciertos acústicos y ciclos de cine nacional.',
     'La Perlita (zona céntrica Av. Asconapé)',
     'https://www.google.com/maps/search/?api=1&query=Teatro+Municipal+Leopoldo+Marechal+Moreno',
     'teatro-marechal'),
    ('patio-gastronomico-robles', 'Patio Gastronómico y Foodtrucks Los Robles', 'La Reja / Los Robles', 'comida', 6500,
     'Hamburguesas artesanales, empanadas al disco, licuados y opciones al aire libre rodeados de bosque.',
     'La Perlita Ramal 26',
     'https://www.google.com/maps/search/?api=1&query=Reserva+Los+Robles+Patio+Gastronomico+Moreno',
     'patio-robles'),
    ('bodegon-centro', 'Bodegón & Parrilla Tradicional del Centro', 'Centro', 'comida', 9500,
     'Platos abundantes para compartir, minutas clásicas, pastas caseras y parrillada criolla.',
     'La Perlita (zona Estación Moreno)',
     'https://www.google.com/maps/search/?api=1&query=Restaurantes+y+Parrillas+Moreno+Centro',
     'bodegon-centro'),
    ('merienda-paso-del-rey', 'Café & Pastelería Artesanal Frente a Plaza Buján', 'Paso del Rey', 'comida', 4500,
     'Merienda completa con café de especialidad, medialunas, tostados y tortas caseras.',
     'La Perlita Ramales Ruta 7',
     'https://www.google.com/maps/search/?api=1&query=Cafeterias+Plaza+Bujan+Paso+del+Rey',
     'merienda-paso-del-rey'),
    ('parrilla-francisco-alvarez', 'Almacén de Campo y Parrilla Francisco Álvarez', 'Francisco Álvarez', 'comida', 8500,
     'Ambiente campestre cerca de la estación con empanadas fritas, asado y picadas regionales.',
     'La Perlita Ramal Francisco Álvarez / Tren Sarmiento',
     'https://www.google.com/maps/search/?api=1&query=Parrillas+Francisco+Alvarez+Moreno',
     'parrilla-alvarez')
) AS p(place_id, name, zone_name, category, price_per_person, description, buses, maps_url, photo_key)
JOIN zones z ON z.name = p.zone_name
ON CONFLICT (place_id) DO NOTHING;

COMMIT;
