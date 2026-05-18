"""
Simulador de Máquina de Turing - Práctica de Computabilidad
Lenguaje reconocido: L = {0^n 1^n | n >= 1}
"""

from typing import Dict, Tuple, Optional

class Cinta:
    """
    Representa la cinta infinita de la Máquina de Turing.
    Se utiliza un diccionario para simular la memoria infinita hacia ambos lados,
    evitando los errores clásicos de desbordamiento (IndexError) de las listas tradicionales.
    """
    def __init__(self, cadena_inicial: str, simbolo_blanco: str = '_'):
        self.simbolo_blanco = simbolo_blanco
        # Inicializamos la cinta cargando la cadena en posiciones secuenciales.
        self.memoria: Dict[int, str] = {i: char for i, char in enumerate(cadena_inicial)}
        self.cabeza: int = 0  # La cabeza lectora inicia en el índice 0

    def leer(self) -> str:
        """Lee el símbolo en la posición actual de la cabeza."""
        return self.memoria.get(self.cabeza, self.simbolo_blanco)

    def escribir(self, simbolo: str):
        """Escribe un símbolo en la celda actual."""
        self.memoria[self.cabeza] = simbolo

    def mover(self, direccion: str):
        """Mueve la cabeza lectora hacia la Izquierda (L) o Derecha (R)."""
        if direccion == 'R':
            self.cabeza += 1
        elif direccion == 'L':
            self.cabeza -= 1

    def obtener_estado_visual(self) -> str:
        """Devuelve una representación visual de la parte activa de la cinta."""
        if not self.memoria:
            return f"[{self.simbolo_blanco}]"
            
        min_idx = min(self.memoria.keys())
        max_idx = max(self.memoria.keys())
        
        # Recorremos la cinta para dibujarla
        cinta_str = ""
        for i in range(min_idx, max_idx + 1):
            char = self.memoria.get(i, self.simbolo_blanco)
            if i == self.cabeza:
                cinta_str += f" >{char}< " # Resalta la cabeza lectora
            else:
                cinta_str += f"  {char}  "
        return cinta_str.strip()


class MaquinaTuring:
    """
    Controlador lógico de la Máquina de Turing.
    Contiene los estados, las transiciones y ejecuta el ciclo de procesamiento.
    """
    def __init__(self):
        self.estado_actual = 'q0'
        self.estado_aceptacion = 'q_accept'
        self.estado_rechazo = 'q_reject'
        self.pasos_ejecutados = 0
        self.limite_pasos = 1000  # Prevención del Halting Problem (bucles infinitos)
        
        # Tabla de transiciones
        # Llave: (Estado_Actual, Simbolo_Leido) -> Valor: (Nuevo_Estado, Simbolo_Escrito, Direccion)
        self.reglas_transicion: Dict[Tuple[str, str], Tuple[str, str, str]] = {
            # q0: Busca un '0' para transformarlo en 'X'
            ('q0', '0'): ('q1', 'X', 'R'),
            ('q0', 'Y'): ('q3', 'Y', 'R'), # Si solo hay 'Y', verificamos el final
            
            # q1: Salta los '0's y las 'Y's buscando el primer '1'
            ('q1', '0'): ('q1', '0', 'R'),
            ('q1', 'Y'): ('q1', 'Y', 'R'),
            ('q1', '1'): ('q2', 'Y', 'L'), # Encuentra el '1', lo hace 'Y' y regresa
            
            # q2: Regresa a la izquierda saltando 'Y's y '0's hasta encontrar 'X'
            ('q2', 'Y'): ('q2', 'Y', 'L'),
            ('q2', '0'): ('q2', '0', 'L'),
            ('q2', 'X'): ('q0', 'X', 'R'), # Vuelve a q0 para buscar el siguiente '0'
            
            # q3: Verifica que ya no queden '0's ni '1's rezagados
            ('q3', 'Y'): ('q3', 'Y', 'R'),
            ('q3', '_'): ('q_accept', '_', 'R') # Si llega al blanco, la cadena es válida
        }

    def procesar(self, cadena: str, modo_verboso: bool = False) -> bool:
        """
        Ejecuta la máquina sobre una cadena.
        Retorna True si es aceptada, False si es rechazada o entra en un bucle.
        """
        cinta = Cinta(cadena)
        self.estado_actual = 'q0'
        self.pasos_ejecutados = 0

        if modo_verboso:
            print("\n--- INICIO DE PROCESAMIENTO ---")

        while self.estado_actual not in (self.estado_aceptacion, self.estado_rechazo):
            # 1. Condición de parada artificial (Problema de la parada)
            if self.pasos_ejecutados > self.limite_pasos:
                print("\n[!] ERROR: Se alcanzó el límite de pasos. Posible bucle infinito.")
                return False

            # 2. Leer símbolo
            simbolo_leido = cinta.leer()

            if modo_verboso:
                print(f"Paso {self.pasos_ejecutados:02d} | Estado: {self.estado_actual} | Cinta: {cinta.obtener_estado_visual()}")

            # 3. Buscar regla de transición
            transicion = self.reglas_transicion.get((self.estado_actual, simbolo_leido))

            # 4. Aplicar regla o rechazar
            if transicion is None:
                # Si no hay regla definida para (estado, simbolo), la cadena es inválida
                self.estado_actual = self.estado_rechazo
                break

            nuevo_estado, simbolo_escribir, direccion = transicion
            
            cinta.escribir(simbolo_escribir)
            cinta.mover(direccion)
            self.estado_actual = nuevo_estado
            self.pasos_ejecutados += 1

        if modo_verboso:
            print(f"ESTADO FINAL: {self.estado_actual}")
            print("--------------------------------\n")

        return self.estado_actual == self.estado_aceptacion

class InterfazCLI:
    """Maneja la vista y la interacción con el usuario de manera intuitiva."""
    
    @staticmethod
    def limpiar_pantalla():
        print("\n" * 50)

    def iniciar(self):
        maquina = MaquinaTuring()
        
        while True:
            print("====================================================")
            print("  SIMULADOR DE MÁQUINA DE TURING (L = 0^n 1^n)  ")
            print("====================================================")
            print("Esta máquina valida que una cadena contenga una")
            print("cantidad 'n' de ceros seguida de 'n' unos (Ej. 0011)")
            print("----------------------------------------------------")
            
            entrada = input("Ingrese una cadena binaria (o 'salir' para terminar): ").strip()
            
            if entrada.lower() == 'salir':
                print("Finalizando simulador. ¡Hasta pronto!")
                break
                
            if not entrada:
                print("\n[!] Error: No puede ingresar una cadena vacía.\n")
                continue

            # Se eliminó la pregunta y se fuerza el modo verboso a True siempre
            resultado = maquina.procesar(entrada, modo_verboso=True)
            
            print("================= RESULTADO ==================")
            print(f"Cadena evaluada : '{entrada}'")
            print(f"Pasos ejecutados: {maquina.pasos_ejecutados}")
            if resultado:
                print("Veredicto       :  ACEPTADA")
            else:
                print("Veredicto       :  RECHAZADA")
            print("==============================================\n")

if __name__ == "__main__":
    # Inicia la aplicación instanciando la interfaz gráfica de consola
    app = InterfazCLI()
    app.iniciar()