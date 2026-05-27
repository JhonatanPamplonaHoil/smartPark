"""
smartPark - Integración con Supabase PostgreSQL
"""

from supabase import create_client, Client
from typing import Optional, Dict, List
import os
from dotenv import load_dotenv

load_dotenv()

# UUIDs de Estados (del seeds.sql)
ESTADO_LIBRE_ID    = "a7ad96b2-f0f9-421e-8789-3f5bef11bd2e"
ESTADO_OCUPADO_ID  = "f03481b1-7028-415c-803c-b7027e79637d"

# UUIDs de Barreras (del seeds.sql)
BARRERA_ENTRADA_ID = "631acb63-5d03-4565-972f-2ee5965cf637"
BARRERA_SALIDA_ID  = "5415ee8c-9faa-4e1b-a0d2-524901721967"


class SupabaseManager:
    """Gestor de conexión y operaciones con Supabase PostgreSQL"""

    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        """Inicializa el cliente de Supabase"""
        self.url = url or os.getenv("SUPABASE_URL")
        self.key = key or os.getenv("SUPABASE_KEY")

        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL y SUPABASE_KEY son requeridos")

        self.client: Client = create_client(self.url, self.key)
        print("[DB] Conectado a Supabase")

    # ------------------------------------------------------------------
    # Configuración
    # ------------------------------------------------------------------

    def get_configuracion(self, clave: str) -> Optional[str]:
        """Obtiene un valor de configuración del sistema"""
        try:
            response = (
                self.client.table("configuracion_sistema")
                .select("valor")
                .eq("clave", clave)
                .execute()
            )
            if response.data:
                return response.data[0]["valor"]
            return None
        except Exception as e:
            print(f"[ERROR DB] Obteniendo configuración '{clave}': {e}")
            return None

    # ------------------------------------------------------------------
    # Cajones
    # ------------------------------------------------------------------

    def get_all_cajones(self) -> List[Dict]:
        """Obtiene todos los cajones del sistema"""
        try:
            response = self.client.table("cajon").select("*").execute()
            return response.data or []
        except Exception as e:
            print(f"[ERROR DB] Obteniendo cajones: {e}")
            return []

    def actualizar_estado_cajon(self, codigo_cajon: str, ocupado: bool) -> bool:
        """
        Actualiza el estado de un cajón.
        Los triggers trg_cajon_ocupado / trg_cajon_libre se disparan
        automáticamente en Supabase para gestionar la tabla visita.

        Args:
            codigo_cajon: Código del cajón (ej: "A-01")
            ocupado:      True si está ocupado, False si está libre
        Returns:
            True si la actualización fue exitosa
        """
        try:
            estado_id = ESTADO_OCUPADO_ID if ocupado else ESTADO_LIBRE_ID

            response = (
                self.client.table("cajon")
                .update({"estado_id": estado_id})
                .eq("codigo", codigo_cajon)
                .execute()
            )

            if response.data and len(response.data) > 0:
                estado_texto = "OCUPADO" if ocupado else "LIBRE"
                print(f"[DB] Cajón {codigo_cajon}: {estado_texto}")
                return True

            print(f"[WARN DB] Cajón {codigo_cajon} no encontrado en BD")
            return False

        except Exception as e:
            print(f"[ERROR DB] Actualizando cajón {codigo_cajon}: {e}")
            return False

    def get_espacio_disponible(self) -> int:
        """Cuenta cuántos cajones están libres"""
        try:
            response = (
                self.client.table("cajon")
                .select("id")
                .eq("estado_id", ESTADO_LIBRE_ID)
                .execute()
            )
            return len(response.data) if response.data else 0
        except Exception as e:
            print(f"[ERROR DB] Contando espacios libres: {e}")
            return 0

    # ------------------------------------------------------------------
    # Barreras  (via RPC — disparan log_hardware automáticamente)
    # ------------------------------------------------------------------

    def abrir_barrera_entrada(self, barrera_id: str = BARRERA_ENTRADA_ID) -> bool:
        """Abre la barrera de entrada llamando a fn_abrir_barrera en Supabase"""
        try:
            response = self.client.rpc(
                "fn_abrir_barrera", {"p_barrera_id": barrera_id}
            ).execute()
            print(f"[BARRERA] Entrada abierta: {response.data}")
            return True
        except Exception as e:
            print(f"[ERROR BARRERA] Abriendo entrada: {e}")
            return False

    def cerrar_barrera_entrada(self, barrera_id: str = BARRERA_ENTRADA_ID) -> bool:
        """Cierra la barrera de entrada llamando a fn_cerrar_barrera en Supabase"""
        try:
            response = self.client.rpc(
                "fn_cerrar_barrera", {"p_barrera_id": barrera_id}
            ).execute()
            print(f"[BARRERA] Entrada cerrada: {response.data}")
            return True
        except Exception as e:
            print(f"[ERROR BARRERA] Cerrando entrada: {e}")
            return False

    def abrir_barrera_salida(self, barrera_id: str = BARRERA_SALIDA_ID) -> bool:
        """Abre la barrera de salida"""
        try:
            response = self.client.rpc(
                "fn_abrir_barrera", {"p_barrera_id": barrera_id}
            ).execute()
            print(f"[BARRERA] Salida abierta: {response.data}")
            return True
        except Exception as e:
            print(f"[ERROR BARRERA] Abriendo salida: {e}")
            return False

    def cerrar_barrera_salida(self, barrera_id: str = BARRERA_SALIDA_ID) -> bool:
        """Cierra la barrera de salida"""
        try:
            response = self.client.rpc(
                "fn_cerrar_barrera", {"p_barrera_id": barrera_id}
            ).execute()
            print(f"[BARRERA] Salida cerrada: {response.data}")
            return True
        except Exception as e:
            print(f"[ERROR BARRERA] Cerrando salida: {e}")
            return False
