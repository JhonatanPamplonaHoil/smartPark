-- =========================================
-- EXTENSIONES
-- =========================================

CREATE EXTENSION IF NOT EXISTS pg_stat_statements WITH SCHEMA public;
CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;

COMMENT ON EXTENSION pg_stat_statements IS
'track planning and execution statistics of all SQL statements executed';

COMMENT ON EXTENSION pgcrypto IS
'cryptographic functions';


-- =========================================
-- ENUMS
-- =========================================

CREATE TYPE public.accion_barrera_enum AS ENUM (
    'Apertura',
    'Cierre'
);

CREATE TYPE public.estado_cajon_enum AS ENUM (
    'Libre',
    'Ocupado'
);

CREATE TYPE public.estado_usuario_enum AS ENUM (
    'Activo',
    'Pendiente',
    'Inactivo'
);

CREATE TYPE public.estado_visita_enum AS ENUM (
    'Activo',
    'Completado'
);

CREATE TYPE public.modo_barrera_enum AS ENUM (
    'Automatico',
    'Manual'
);

CREATE TYPE public.rol_nombre_enum AS ENUM (
    'Administrador',
    'Empleado',
    'Cliente'
);


-- =========================================
-- TABLAS
-- =========================================

CREATE TABLE public.barrera (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    identificador text NOT NULL,
    estado_actual text DEFAULT 'Cerrada' NOT NULL,
    modo_operacion public.modo_barrera_enum
        DEFAULT 'Automatico' NOT NULL,

    CONSTRAINT barrera_pkey PRIMARY KEY (id),

    CONSTRAINT barrera_identificador_key
        UNIQUE (identificador),

    CONSTRAINT barrera_estado_actual_check
        CHECK (
            estado_actual IN ('Abierta', 'Cerrada')
        )
);

CREATE TABLE public.estado_cajon (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    nombre public.estado_cajon_enum NOT NULL,

    CONSTRAINT estado_cajon_pkey PRIMARY KEY (id),

    CONSTRAINT estado_cajon_nombre_key
        UNIQUE (nombre)
);

CREATE TABLE public.estado_usuario (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    estado_nombre public.estado_usuario_enum NOT NULL,
    estado_valor integer NOT NULL,

    CONSTRAINT estado_usuario_pkey PRIMARY KEY (id),

    CONSTRAINT estado_usuario_estado_nombre_key
        UNIQUE (estado_nombre),

    CONSTRAINT estado_usuario_estado_valor_key
        UNIQUE (estado_valor)
);

CREATE TABLE public.rol (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    rol_nombre public.rol_nombre_enum NOT NULL,
    rol_valor integer NOT NULL,

    CONSTRAINT rol_pkey PRIMARY KEY (id),

    CONSTRAINT rol_rol_nombre_key
        UNIQUE (rol_nombre),

    CONSTRAINT rol_rol_valor_key
        UNIQUE (rol_valor)
);

CREATE TABLE public.cajon (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    codigo varchar(20) NOT NULL,
    piso text,
    zona text,
    estado_id uuid,
    updated_at timestamptz DEFAULT now() NOT NULL,

    CONSTRAINT cajon_pkey PRIMARY KEY (id),

    CONSTRAINT cajon_codigo_key
        UNIQUE (codigo),

    CONSTRAINT cajon_estado_id_fkey
        FOREIGN KEY (estado_id)
        REFERENCES public.estado_cajon(id)
);

CREATE TABLE public.usuario (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    nombre text NOT NULL,
    telefono varchar(20),
    auth_key varchar(32),
    password_hash text NOT NULL,
    password_reset_token text,
    email text NOT NULL,
    created_at timestamptz DEFAULT now() NOT NULL,
    updated_at timestamptz DEFAULT now() NOT NULL,
    verification_token text,
    rol_id uuid NOT NULL,
    estado_id uuid,

    CONSTRAINT usuario_pkey PRIMARY KEY (id),

    CONSTRAINT usuario_email_key
        UNIQUE (email),

    CONSTRAINT usuario_rol_id_fkey
        FOREIGN KEY (rol_id)
        REFERENCES public.rol(id),

    CONSTRAINT usuario_estado_id_fkey
        FOREIGN KEY (estado_id)
        REFERENCES public.estado_usuario(id)
);

CREATE TABLE public.log_hardware (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    barrera_id uuid NOT NULL,
    accion public.accion_barrera_enum NOT NULL,
    modo public.modo_barrera_enum
        DEFAULT 'Automatico' NOT NULL,
    ejecutado_por uuid,
    fecha_hora timestamptz DEFAULT now() NOT NULL,

    CONSTRAINT log_hardware_pkey PRIMARY KEY (id),

    CONSTRAINT log_hardware_barrera_id_fkey
        FOREIGN KEY (barrera_id)
        REFERENCES public.barrera(id),

    CONSTRAINT log_hardware_ejecutado_por_fkey
        FOREIGN KEY (ejecutado_por)
        REFERENCES public.usuario(id)
);

CREATE TABLE public.visita (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    cajon_id uuid NOT NULL,
    fecha_entrada timestamptz DEFAULT now() NOT NULL,
    fecha_salida timestamptz,
    estado public.estado_visita_enum
        DEFAULT 'Activo' NOT NULL,

    CONSTRAINT visita_pkey PRIMARY KEY (id),

    CONSTRAINT visita_cajon_id_fkey
        FOREIGN KEY (cajon_id)
        REFERENCES public.cajon(id)
);

CREATE TABLE public.configuracion_sistema (
    clave text NOT NULL,
    valor text NOT NULL,
    descripcion text,

    CONSTRAINT configuracion_sistema_pkey
        PRIMARY KEY (clave)
);


-- =========================================
-- COMMENTS
-- =========================================

COMMENT ON COLUMN public.cajon.updated_at IS
'Última actualización detectada por la cámara ESP32';

COMMENT ON TABLE public.configuracion_sistema IS
'Parámetros globales editables desde el dashboard Yii2';

COMMENT ON TABLE public.estado_usuario IS
'Catálogo de estados de cuenta de usuario';

COMMENT ON COLUMN public.estado_usuario.estado_valor IS
'10=Activo, 5=Pendiente, 1=Inactivo';

COMMENT ON COLUMN public.log_hardware.ejecutado_por IS
'NULL indica apertura/cierre automático por sensor';

COMMENT ON TABLE public.rol IS
'Catálogo de roles del sistema';

COMMENT ON COLUMN public.rol.rol_valor IS
'10=Administrador, 20=Empleado, 30=Cliente';

COMMENT ON TABLE public.usuario IS
'Usuarios del sistema: administradores, empleados y clientes';

COMMENT ON COLUMN public.usuario.estado_id IS
'Por defecto "Pendiente" hasta verificar email';


-- =========================================
-- FUNCIONES
-- =========================================

CREATE FUNCTION public._fn_cambiar_estado_barrera(
    p_barrera_id uuid,
    p_nuevo_estado text,
    p_accion public.accion_barrera_enum,
    p_ejecutado_por uuid DEFAULT NULL
)
RETURNS text
LANGUAGE plpgsql
AS $$
DECLARE
    v_modo barrera.modo_operacion%TYPE;
BEGIN

    UPDATE barrera
       SET estado_actual = p_nuevo_estado
     WHERE id = p_barrera_id
       AND estado_actual <> p_nuevo_estado
    RETURNING modo_operacion INTO v_modo;

    IF NOT FOUND THEN

        IF NOT EXISTS (
            SELECT 1
            FROM barrera
            WHERE id = p_barrera_id
        ) THEN

            RAISE EXCEPTION
                'Barrera % no encontrada',
                p_barrera_id;

        ELSE

            RETURN format(
                'Barrera %s ya se encontraba en estado %s',
                p_barrera_id,
                p_nuevo_estado
            );

        END IF;

    END IF;

    INSERT INTO log_hardware (
        barrera_id,
        accion,
        modo,
        ejecutado_por,
        fecha_hora
    )
    VALUES (
        p_barrera_id,
        p_accion,
        v_modo,
        p_ejecutado_por,
        clock_timestamp()
    );

    RETURN format(
        'Barrera %s en estado %s correctamente',
        p_barrera_id,
        p_nuevo_estado
    );

END;
$$;

CREATE FUNCTION public.fn_abrir_barrera(
    p_barrera_id uuid,
    p_ejecutado_por uuid DEFAULT NULL
)
RETURNS text
LANGUAGE plpgsql
AS $$
BEGIN

    RETURN _fn_cambiar_estado_barrera(
        p_barrera_id,
        'Abierta',
        'Apertura',
        p_ejecutado_por
    );

END;
$$;

CREATE FUNCTION public.fn_cerrar_barrera(
    p_barrera_id uuid,
    p_ejecutado_por uuid DEFAULT NULL
)
RETURNS text
LANGUAGE plpgsql
AS $$
BEGIN

    RETURN _fn_cambiar_estado_barrera(
        p_barrera_id,
        'Cerrada',
        'Cierre',
        p_ejecutado_por
    );

END;
$$;

CREATE FUNCTION public.fn_set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE FUNCTION public.fn_trg_cajon_ocupado()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_estado_ocupado uuid;
BEGIN

    SELECT id
    INTO v_estado_ocupado
    FROM estado_cajon
    WHERE nombre = 'Ocupado';

    IF NEW.estado_id = v_estado_ocupado
       AND OLD.estado_id <> v_estado_ocupado THEN

        INSERT INTO visita (
            cajon_id,
            fecha_entrada,
            estado
        )
        VALUES (
            NEW.id,
            NOW(),
            'Activo'
        );

    END IF;

    RETURN NEW;

END;
$$;

CREATE FUNCTION public.fn_trg_cajon_libre()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_estado_libre uuid;
BEGIN

    SELECT id
    INTO v_estado_libre
    FROM estado_cajon
    WHERE nombre = 'Libre';

    IF NEW.estado_id = v_estado_libre
       AND OLD.estado_id <> v_estado_libre THEN

        UPDATE visita
           SET fecha_salida = NOW(),
               estado = 'Completado'
         WHERE cajon_id = NEW.id
           AND estado = 'Activo';

    END IF;

    RETURN NEW;

END;
$$;

CREATE FUNCTION public.fn_trg_validar_visita_unica()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN

    IF EXISTS (
        SELECT 1
        FROM visita
        WHERE cajon_id = NEW.cajon_id
          AND estado = 'Activo'
          AND id <> NEW.id
    ) THEN

        RAISE EXCEPTION
        'El cajón % ya tiene una visita activa.',
        NEW.cajon_id;

    END IF;

    RETURN NEW;

END;
$$;


-- =========================================
-- INDICES
-- =========================================

CREATE INDEX idx_cajon
ON public.cajon(id);

CREATE INDEX idx_cajon_estado_id
ON public.cajon(estado_id);

CREATE INDEX idx_log_hardware_barrera_id
ON public.log_hardware(barrera_id);

CREATE INDEX idx_log_hardware_ejecutado_por
ON public.log_hardware(ejecutado_por);

CREATE INDEX idx_log_hardware_fecha
ON public.log_hardware(fecha_hora DESC);

CREATE INDEX idx_usuario_estado_id
ON public.usuario(estado_id);

CREATE INDEX idx_usuario_rol_id
ON public.usuario(rol_id);

CREATE INDEX idx_visita_cajon_id
ON public.visita(cajon_id);

CREATE INDEX idx_visita_activa
ON public.visita(cajon_id)
WHERE estado = 'Activo';


-- =========================================
-- TRIGGERS
-- =========================================

CREATE TRIGGER trg_cajon_updated_at
BEFORE UPDATE ON public.cajon
FOR EACH ROW
EXECUTE FUNCTION public.fn_set_updated_at();

CREATE TRIGGER trg_usuario_updated_at
BEFORE UPDATE ON public.usuario
FOR EACH ROW
EXECUTE FUNCTION public.fn_set_updated_at();

CREATE TRIGGER trg_cajon_ocupado
AFTER UPDATE OF estado_id
ON public.cajon
FOR EACH ROW
EXECUTE FUNCTION public.fn_trg_cajon_ocupado();

CREATE TRIGGER trg_cajon_libre
AFTER UPDATE
ON public.cajon
FOR EACH ROW
EXECUTE FUNCTION public.fn_trg_cajon_libre();

CREATE TRIGGER trg_validar_visita_unica
BEFORE INSERT
ON public.visita
FOR EACH ROW
EXECUTE FUNCTION public.fn_trg_validar_visita_unica();


-- =========================================
-- POLICIES / RLS
-- =========================================

ALTER TABLE public.barrera ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.cajon ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.configuracion_sistema ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.log_hardware ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.usuario ENABLE ROW LEVEL SECURITY;

CREATE POLICY cajon_select_all
ON public.cajon
FOR SELECT
USING (true);