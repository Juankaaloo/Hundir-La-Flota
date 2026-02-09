import random                    # Para generar posiciones y decisiones aleatorias
from collections import deque    # Cola eficiente para la IA (primero en entrar, primero en salir)

# =========================
# Configuración del juego
# =========================
SIZE = 10                        # Tablero de 10x10
SHIPS = [5, 4, 3, 3, 2]         # Lista con el tamaño de cada barco (5 barcos en total)

# Símbolos que representan cada estado de una casilla
WATER = "~"    # Agua (casilla vacía)
SHIP = "O"     # Barco (solo visible en tu propio tablero, el enemigo no lo ve)
HIT = "X"      # Impacto (disparo acertado sobre un barco)
MISS = "·"     # Fallo (disparo al agua)

# =========================
# Utilidades
# =========================
def clear_screen():
    # Simula limpiar la pantalla imprimiendo líneas en blanco
    # (no usa librerías externas como 'os')
    print("\n" * 3)

def create_board():
    # Crea un tablero 10x10 relleno de agua "~"
    # Es una lista de listas (matriz 2D)
    return [[WATER for _ in range(SIZE)] for _ in range(SIZE)]

def in_bounds(r, c):
    # Comprueba que una coordenada (fila, columna) está dentro del tablero
    # r y c deben estar entre 0 y 9
    return 0 <= r < SIZE and 0 <= c < SIZE

def parse_coord(text):
    """
    Convierte texto del usuario a coordenadas numéricas.
    Ejemplo: "A1" -> (0, 0), "J10" -> (9, 9)
    Las letras van de A a J (filas) y los números de 1 a 10 (columnas)
    """
    text = text.strip().upper()          # Limpia espacios y pone en mayúsculas

    # Validar longitud: mínimo 2 caracteres ("A1"), máximo 3 ("J10")
    if len(text) < 2 or len(text) > 3:
        return None                      # Coordenada inválida

    letter = text[0]                     # Primer carácter = letra de la fila
    if letter < "A" or letter > "J":     # Solo acepta letras de A a J
        return None

    num_part = text[1:]                  # El resto = número de la columna
    if not num_part.isdigit():           # Verificar que sea un número
        return None

    num = int(num_part)
    if not (1 <= num <= 10):             # Solo acepta columnas del 1 al 10
        return None

    row = ord(letter) - ord("A")         # Convierte letra a índice: A=0, B=1, ..., J=9
    col = num - 1                        # Convierte número a índice: 1→0, 2→1, ..., 10→9
    return row, col

def coord_to_str(r, c):
    # Hace lo contrario de parse_coord: convierte (0,0) a "A1", (9,9) a "J10"
    return f"{chr(ord('A') + r)}{c + 1}"

def print_boards(my_board, enemy_view):
    """
    Imprime los dos tableros lado a lado:
    - my_board: tu tablero (puedes ver tus barcos)
    - enemy_view: lo que sabes del enemigo (solo tus impactos y fallos)
    """
    # Cabecera con números de columna (1-10)
    header = "   " + " ".join([str(i).rjust(2) for i in range(1, SIZE + 1)])
    print("TU TABLERO".ljust(28) + "TABLERO ENEMIGO (lo que sabes)")
    print(header.ljust(28) + header)

    for r in range(SIZE):                          # Recorre cada fila
        row_label = chr(ord("A") + r)              # Letra de la fila (A, B, C...)

        # Construir fila izquierda (tu tablero)
        left = []
        for c in range(SIZE):
            cell = my_board[r][c]
            left.append(cell.rjust(2))             # Alinea a la derecha con 2 caracteres

        # Construir fila derecha (tablero enemigo)
        right = []
        for c in range(SIZE):
            cell = enemy_view[r][c]
            right.append(cell.rjust(2))

        # Imprime ambas filas en la misma línea, separadas
        print(f"{row_label} " + " ".join(left).ljust(26) + f" {row_label} " + " ".join(right))

def can_place_ship(board, r, c, length, horizontal):
    """
    Comprueba si un barco de tamaño 'length' cabe en la posición (r, c).
    horizontal=True → el barco va hacia la derecha (misma fila)
    horizontal=False → el barco va hacia abajo (misma columna)
    """
    # dr, dc = dirección de expansión del barco
    dr, dc = (0, 1) if horizontal else (1, 0)
    # (0,1) = avanza en columnas (horizontal)
    # (1,0) = avanza en filas (vertical)

    # Calcular dónde terminaría el barco
    end_r = r + dr * (length - 1)
    end_c = c + dc * (length - 1)

    # ¿Se sale del tablero?
    if not in_bounds(end_r, end_c):
        return False

    # Comprobar que todas las casillas que ocuparía están libres (son agua)
    for i in range(length):
        rr = r + dr * i
        cc = c + dc * i
        if board[rr][cc] != WATER:       # Si hay otro barco ahí, no cabe
            return False
    return True                          # Todo libre, se puede colocar

def place_ship(board, r, c, length, horizontal):
    """
    Coloca el barco en el tablero y devuelve la lista de coordenadas que ocupa.
    """
    dr, dc = (0, 1) if horizontal else (1, 0)
    coords = []
    for i in range(length):
        rr = r + dr * i
        cc = c + dc * i
        board[rr][cc] = SHIP             # Marca la casilla como barco "O"
        coords.append((rr, cc))          # Guarda la coordenada
    return coords

def random_place_all_ships(board):
    """
    Coloca todos los barcos de la lista SHIPS en posiciones aleatorias.
    Reintenta hasta encontrar una posición válida para cada uno.
    Devuelve una lista de sets, donde cada set contiene las coordenadas de un barco.
    """
    ships_coords = []
    for length in SHIPS:                 # Para cada barco (5, 4, 3, 3, 2)
        placed = False
        while not placed:                # Sigue intentando hasta colocarlo
            horizontal = random.choice([True, False])   # Orientación aleatoria
            r = random.randrange(SIZE)                  # Fila aleatoria (0-9)
            c = random.randrange(SIZE)                  # Columna aleatoria (0-9)
            if can_place_ship(board, r, c, length, horizontal):
                coords = place_ship(board, r, c, length, horizontal)
                ships_coords.append(set(coords))        # Guarda como set para búsquedas rápidas
                placed = True
    return ships_coords

def all_sunk(ships_list, hits_set):
    """
    Comprueba si TODOS los barcos han sido hundidos.
    Un barco está hundido si TODAS sus coordenadas están en el set de impactos.
    ship.issubset(hits_set) = ¿todas las casillas del barco fueron acertadas?
    """
    return all(ship.issubset(hits_set) for ship in ships_list)

def apply_shot(board, ships_list, hits_set, r, c):
    """
    Ejecuta un disparo en la posición (r, c) del tablero real.
    Devuelve una tupla: (resultado, hundido)
    - resultado: "hit" (acertó), "miss" (agua), "repeat" (ya disparó ahí)
    - hundido: True si ese disparo hundió un barco completo
    """
    cell = board[r][c]

    # Si ya se disparó ahí (ya es impacto o fallo), es repetido
    if cell == HIT or cell == MISS:
        return "repeat", False

    if cell == SHIP:                     # ¡Hay un barco!
        board[r][c] = HIT               # Marcar como impactado
        hits_set.add((r, c))            # Añadir al set de impactos

        # Comprobar si este disparo hundió algún barco:
        # Busca si algún barco tiene TODAS sus coordenadas impactadas
        # Y además este disparo pertenece a ese barco
        sunk = any(ship.issubset(hits_set) and (r, c) in ship for ship in ships_list)
        return "hit", sunk
    else:                                # Era agua
        board[r][c] = MISS              # Marcar como fallo
        return "miss", False

# =========================
# IA CPU (estrategia simple)
# =========================
class CPU:
    """
    Inteligencia artificial del enemigo.
    Estrategia:
    1. Si tiene casillas "objetivo" (vecinas a un impacto previo), dispara ahí primero.
    2. Si no, dispara a una casilla aleatoria entre las que quedan.
    """
    def __init__(self):
        # Set con TODAS las casillas disponibles (aún no disparadas)
        self.available = {(r, c) for r in range(SIZE) for c in range(SIZE)}
        # Cola de casillas prioritarias (vecinas a impactos)
        self.targets = deque()

    def next_shot(self):
        # Primero intenta disparar a casillas prioritarias (cerca de impactos)
        while self.targets:
            rc = self.targets.popleft()          # Saca la primera de la cola
            if rc in self.available:              # ¿Aún no se disparó ahí?
                self.available.remove(rc)         # La quita de disponibles
                return rc                        # ¡Dispara aquí!

        # Si no hay objetivos prioritarios, elige una casilla aleatoria
        rc = random.choice(tuple(self.available))
        self.available.remove(rc)
        return rc

    def feed_result(self, r, c, result):
        """
        Recibe el resultado del disparo. Si acertó, añade las 4 casillas
        vecinas (arriba, abajo, izquierda, derecha) como objetivos prioritarios.
        Así la IA "persigue" el barco que tocó.
        """
        if result == "hit":
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:  # 4 direcciones
                rr, cc = r + dr, c + dc
                if in_bounds(rr, cc) and (rr, cc) in self.available:
                    self.targets.append((rr, cc))   # Añade como objetivo

# =========================
# Juego principal
# =========================
def main():
    random.seed()    # Inicializa el generador aleatorio (usa reloj del sistema)

    # Crear los tableros REALES (contienen la posición de todos los barcos)
    player_board = create_board()     # Tablero del jugador
    cpu_board = create_board()        # Tablero de la CPU

    # Colocar barcos aleatoriamente en ambos tableros
    player_ships = random_place_all_ships(player_board)   # Lista de barcos del jugador
    cpu_ships = random_place_all_ships(cpu_board)         # Lista de barcos de la CPU

    # Sets donde se guardan las coordenadas de los impactos acertados
    player_hits = set()   # Disparos del jugador que acertaron en barcos de la CPU
    cpu_hits = set()      # Disparos de la CPU que acertaron en barcos del jugador

    # Vista del enemigo: lo que el jugador SABE del tablero de la CPU
    # Solo muestra agua, impactos y fallos (nunca barcos sin descubrir)
    enemy_view = create_board()

    cpu_ai = CPU()        # Crear la IA de la CPU

    turn = "player"       # Empieza el jugador

    # Pantalla de bienvenida
    clear_screen()
    print("=== HUNDIR LA FLOTA (Jugador vs CPU) ===")
    print("Coordenadas: A1 ... J10")
    print("En tu tablero verás tus barcos como 'O'.")
    print(f"Disparos acertados: '{HIT}' | fallos: '{MISS}'")
    input("\nPulsa ENTER para empezar...")

    # ========== BUCLE PRINCIPAL DEL JUEGO ==========
    while True:
        clear_screen()
        print_boards(player_board, enemy_view)   # Mostrar ambos tableros

        # --- Comprobar si alguien ganó ---
        if all_sunk(cpu_ships, player_hits):
            print("\n🎉 ¡Has ganado! Hundiste todos los barcos enemigos.")
            break                                # Fin del juego
        if all_sunk(player_ships, cpu_hits):
            print("\n💀 Has perdido. La CPU hundió todos tus barcos.")
            break                                # Fin del juego

        # --- TURNO DEL JUGADOR ---
        if turn == "player":
            print("\n--- TU TURNO ---")
            coord = input("Dispara (ej: B7): ").strip()   # Pedir coordenada

            parsed = parse_coord(coord)                    # Convertir texto a (fila, col)
            if not parsed:                                 # Si es inválida
                print("Coordenada inválida. Usa A1..J10.")
                input("ENTER para continuar...")
                continue                                   # Vuelve a pedir

            r, c = parsed

            # Evitar que dispare a una casilla donde ya disparó
            if enemy_view[r][c] in (HIT, MISS):
                print("Ya disparaste ahí. Elige otra casilla.")
                input("ENTER para continuar...")
                continue

            # Ejecutar el disparo en el tablero REAL de la CPU
            result, sunk = apply_shot(cpu_board, cpu_ships, player_hits, r, c)

            if result == "hit":
                enemy_view[r][c] = HIT           # Actualizar la vista del jugador
                print(f"✅ ¡TOCADO! en {coord_to_str(r, c)}" + (" y HUNDIDO 🔥" if sunk else ""))
            elif result == "miss":
                enemy_view[r][c] = MISS
                print(f"❌ Agua en {coord_to_str(r, c)}")

            input("ENTER para turno de la CPU...")
            turn = "cpu"                         # Pasa el turno a la CPU

        # --- TURNO DE LA CPU ---
        else:
            print("\n--- TURNO DE LA CPU ---")
            r, c = cpu_ai.next_shot()            # La IA elige dónde disparar
            coord_str = coord_to_str(r, c)

            # Ejecutar el disparo en el tablero REAL del jugador
            result, sunk = apply_shot(player_board, player_ships, cpu_hits, r, c)
            cpu_ai.feed_result(r, c, result)     # Informar a la IA del resultado

            if result == "hit":
                print(f"⚠️ La CPU dispara a {coord_str}: TOCADO" + (" y HUNDIDO 😬" if sunk else ""))
            else:
                print(f"La CPU dispara a {coord_str}: Agua")

            input("ENTER para tu turno...")
            turn = "player"                      # Pasa el turno al jugador

# Solo ejecuta main() si este archivo se ejecuta directamente
# (no si se importa como módulo desde otro archivo)
if __name__ == "__main__":
    main()