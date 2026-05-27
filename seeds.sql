--
-- PostgreSQL database dump
--

-- =========================================
-- estado_cajon
-- =========================================

INSERT INTO public.estado_cajon VALUES
('a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', 'Libre'),
('f03481b1-7028-415c-803c-b7027e79637d', 'Ocupado');



-- =========================================
-- estado_usuario
-- =========================================

INSERT INTO public.estado_usuario VALUES
('5c484ffe-75a5-4d00-8101-57551b5111ce', 'Activo', 10),
('3ef7641e-2d31-46b8-a7d7-032ffeaafb8b', 'Pendiente', 5),
('bb00a433-7c00-4f3f-b1db-ea3e06cae505', 'Inactivo', 1);



-- =========================================
-- rol
-- =========================================

INSERT INTO public.rol VALUES
('845a991f-bf74-4d13-bef7-fe6641826b1b', 'Administrador', 10),
('17cb5f12-b1c4-447e-a0f1-bb1aa59da9b7', 'Empleado', 20),
('76fa18ab-3f72-403f-ab2f-79a17eb259cb', 'Cliente', 30);



-- =========================================
-- barrera
-- =========================================

INSERT INTO public.barrera VALUES
('5415ee8c-9faa-4e1b-a0d2-524901721967', 'Salida', 'Cerrada', 'Manual'),
('631acb63-5d03-4565-972f-2ee5965cf637', 'Entrada', 'Abierta', 'Manual');



-- =========================================
-- configuracion_sistema
-- =========================================

INSERT INTO public.configuracion_sistema VALUES
('ENDPOINT_CAM_B', 'http://192.168.1.11/feed', 'Endpoint cámara zona B'),
('HORARIO_CIERRE', '22:00', 'Hora de cierre'),
('HORARIO_APERTURA', '07:00', 'Hora de apertura'),
('ENDPOINT_CAM_A', 'http://192.168.1.10/feed', 'Endpoint cámara zona A'),
('CAPACIDAD_TOTAL', '6', 'Total de cajones del estacionamiento');



-- =========================================
-- cajon
-- =========================================

INSERT INTO public.cajon VALUES
('a750d4f7-2661-41b9-909b-39813e98e57d', 'B-01', '1', 'B', 'a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', '2026-05-21 17:18:20.488312-06'),
('a0cb9073-d6ca-42a9-a37f-21454afa5520', 'C-01', '1', 'C', 'a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', '2026-05-21 17:18:28.233288-06'),
('9e6be453-203f-434d-b4f7-3e10c48b0866', 'A-02', '2', 'A', 'a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', '2026-05-21 17:18:36.166181-06'),
('dc466799-7d50-4166-9db7-06729e03239d', 'B-02', '2', 'B', 'a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', '2026-05-21 17:18:47.369223-06'),
('c55cd2dc-3174-4a45-b494-d068659a8c94', 'C-02', '2', 'C', 'a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', '2026-05-21 17:18:56.689634-06'),
('4f5d046e-e5d3-44bd-8ddb-9fb4ec2f50a5', 'A-01', '1', 'A', 'a7ad96b2-f0f9-421e-8789-3f5bef11bd2e', '2026-05-24 20:58:31.052499-06');



-- =========================================
-- usuario
-- =========================================

INSERT INTO public.usuario VALUES
(
    '1dc444b3-c50e-4ef5-a0e7-d23650e7dbb9',
    'Admin',
    NULL,
    '1j9x3jLHmm1Y2Q70_ZwF3r0HZZXR5wuK',
    '$2y$13$6udp5q2RkvRoutjRn7NZNuGbv4KsCmVacgRXpKfeyK7jdfamOBUZu',
    'OEsbZLweGP-rZ5SzK5uKepLaa8TWoArl_1778462287',
    'admin@gmail.com',
    '2026-05-05 13:50:08.30435-06',
    '2026-05-24 18:03:59.813649-06',
    'h_RwCjq7XvlXQ-dvPdndaNNq7NcPlXcY_1778010608',
    '845a991f-bf74-4d13-bef7-fe6641826b1b',
    '5c484ffe-75a5-4d00-8101-57551b5111ce'
);