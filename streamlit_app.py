import streamlit as st
import os

# --- Playfair Cipher Functions ---

def prepare_key(key):
    """
    Prepara la clave para el cifrado Playfair.
    Elimina duplicados, convierte 'J' en 'I' y llena con el alfabeto restante.
    Prepares the key for Playfair cipher.
    Removes duplicates, converts 'J' to 'I', and fills with the remaining alphabet.
    """
    key = key.upper().replace("J", "I")
    seen_chars = set()
    prepared_key = []
    for char in key:
        if char.isalpha() and char not in seen_chars:
            prepared_key.append(char)
            seen_chars.add(char)

    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ" # J is excluded
    for char in alphabet:
        if char not in seen_chars:
            prepared_key.append(char)
            seen_chars.add(char)
    return prepared_key

def generate_playfair_matrix(prepared_key):
    """
    Genera la matriz 5x5 del cifrado Playfair a partir de la clave preparada.
    Generates the 5x5 Playfair cipher matrix from the prepared key.
    """
    matrix = []
    k = 0
    for i in range(5):
        row = []
        for j in range(5):
            row.append(prepared_key[k])
            k += 1
        matrix.append(row)
    return matrix

def find_position(matrix, char):
    """
    Encuentra la posición (fila, columna) de un carácter en la matriz Playfair.
    Finds the position (row, column) of a character in the Playfair matrix.
    """
    for r in range(5):
        for c in range(5):
            if matrix[r][c] == char:
                return r, c
    return None, None # Should not happen if char is in the alphabet

def prepare_message(message):
    """
    Prepara el mensaje para el cifrado Playfair.
    Convierte a mayúsculas, 'J' a 'I', maneja letras dobles y rellena si es necesario.
    Prepares the message for Playfair cipher.
    Converts to uppercase, 'J' to 'I', handles double letters, and pads if necessary.
    """
    message = message.upper().replace("J", "I")
    prepared = []
    i = 0
    while i < len(message):
        char1 = message[i]
        if not char1.isalpha(): # Skip non-alphabetic characters
            i += 1
            continue

        if i + 1 < len(message):
            char2 = message[i+1]
            if not char2.isalpha(): # Skip non-alphabetic characters
                prepared.append(char1)
                i += 1
                continue

            if char1 == char2:
                prepared.append(char1)
                prepared.append('X') # Insert 'X' for double letters
                i += 1
            else:
                prepared.append(char1)
                prepared.append(char2)
                i += 2
        else:
            prepared.append(char1)
            i += 1
    
    # If the length is odd, add 'X' at the end
    if len(prepared) % 2 != 0:
        prepared.append('X')
    
    # Filter out non-alphabetic characters that might have slipped through
    final_prepared = [char for char in prepared if char.isalpha()]

    # Re-check for odd length after filtering
    if len(final_prepared) % 2 != 0:
        final_prepared.append('X')

    return "".join(final_prepared)


def cifrar_playfair(message, matrix):
    """
    Cifra un mensaje usando el cifrado Playfair.
    Encrypts a message using the Playfair cipher.
    """
    prepared_message = prepare_message(message)
    ciphertext = []

    for i in range(0, len(prepared_message), 2):
        char1 = prepared_message[i]
        char2 = prepared_message[i+1]

        r1, c1 = find_position(matrix, char1)
        r2, c2 = find_position(matrix, char2)

        if r1 == r2: # Same row
            ciphertext.append(matrix[r1][(c1 + 1) % 5])
            ciphertext.append(matrix[r2][(c2 + 1) % 5])
        elif c1 == c2: # Same column
            ciphertext.append(matrix[(r1 + 1) % 5][c1])
            ciphertext.append(matrix[(r2 + 1) % 5][c2])
        else: # Rectangle
            ciphertext.append(matrix[r1][c2])
            ciphertext.append(matrix[r2][c1])
    return "".join(ciphertext)

def descifrar_playfair(ciphertext, matrix):
    """
    Descifra un mensaje cifrado con el cifrado Playfair.
    Decrypts a message encrypted with the Playfair cipher.
    """
    # Ensure the ciphertext is in pairs and uppercase
    ciphertext = ciphertext.upper().replace(" ", "")
    if len(ciphertext) % 2 != 0:
        return "Error: El texto cifrado debe tener un número par de caracteres para descifrar."

    plaintext = []
    for i in range(0, len(ciphertext), 2):
        char1 = ciphertext[i]
        char2 = ciphertext[i+1]

        r1, c1 = find_position(matrix, char1)
        r2, c2 = find_position(matrix, char2)

        if r1 is None or r2 is None:
            return "Error: El texto cifrado contiene caracteres no válidos o no encontrados en la matriz."

        if r1 == r2: # Same row
            plaintext.append(matrix[r1][(c1 - 1 + 5) % 5])
            plaintext.append(matrix[r2][(c2 - 1 + 5) % 5])
        elif c1 == c2: # Same column
            plaintext.append(matrix[(r1 - 1 + 5) % 5][c1])
            plaintext.append(matrix[(r2 - 1 + 5) % 5][c2])
        else: # Rectangle
            plaintext.append(matrix[r1][c2])
            plaintext.append(matrix[r2][c1])
            
    # Post-processing: remove 'X' padding if it was added
    final_plaintext = "".join(plaintext)
    # Simple removal of trailing 'X' and 'X' inserted for double letters
    # This is a heuristic and might not be perfect for all cases
    if final_plaintext.endswith('X'):
        final_plaintext = final_plaintext[:-1]
    final_plaintext = final_plaintext.replace('X', '') # Remove internal X's

    return final_plaintext


# --- Streamlit User Interface ---

st.set_page_config(page_title="Cifrador Playfair", layout="centered")

st.title("🔐 Cifrador Playfair")
st.subheader("(I y J son equivalentes)") # Added this line
st.markdown("---")
st.write("Script desarrollado por **Marcos Sebastian Cunioli** - Especialista en Ciberseguridad")
st.markdown("---")

# Key and Matrix Display Section
st.header("Clave y Matriz Playfair")
key_input = st.text_input("Ingrese la clave (solo letras, sin espacios ni caracteres especiales):", "KEYWORD", key="playfair_key_input")

if key_input:
    prepared_key_chars = prepare_key(key_input)
    playfair_matrix = generate_playfair_matrix(prepared_key_chars)

    st.subheader("Matriz Playfair Generada:")
    matrix_display = ""
    for row in playfair_matrix:
        matrix_display += "| " + " | ".join(row) + " |\n"
    st.code(matrix_display)
else:
    st.warning("Por favor, ingrese una clave para generar la matriz Playfair.")
    playfair_matrix = None # Ensure matrix is None if key is empty


st.markdown("---")

# Encryption Section
st.header("Cifrar Mensaje")
message_to_encrypt = st.text_area("Ingrese el mensaje a cifrar:", height=100, key="encrypt_message")

if st.button("Cifrar Mensaje", key="btn_encrypt"):
    if message_to_encrypt and playfair_matrix:
        try:
            encrypted_text = cifrar_playfair(message_to_encrypt, playfair_matrix)
            st.success(f"**Texto cifrado:** `{encrypted_text}`")
            st.download_button(
                label="Descargar Texto Cifrado",
                data=encrypted_text,
                file_name="mensaje_cifrado_playfair.txt",
                mime="text/plain"
            )
        except Exception as e:
            st.error(f"Error al cifrar: {e}. Asegúrese de que la clave sea válida y el mensaje contenga solo caracteres alfabéticos.")
    else:
        st.warning("Por favor, ingrese un mensaje y una clave válida para cifrar.")

st.markdown("---")

# Decryption Section
st.header("Descifrar Mensaje")

decryption_option = st.radio(
    "¿Cómo desea descifrar el mensaje?",
    ("Ingresar texto cifrado directamente", "Cargar desde un archivo"),
    key="decryption_option"
)

if decryption_option == "Ingresar texto cifrado directamente":
    ciphertext_input = st.text_area("Ingrese el texto cifrado:", height=100, key="decrypt_input")
    key_for_decrypt_input = st.text_input("Ingrese la clave de descifrado (debe coincidir con la clave de cifrado):", "KEYWORD", key="key_for_decrypt_input")

    if st.button("Descifrar Texto", key="btn_decrypt_input"):
        if ciphertext_input and key_for_decrypt_input:
            prepared_key_decrypt = prepare_key(key_for_decrypt_input)
            matrix_decrypt = generate_playfair_matrix(prepared_key_decrypt)
            try:
                decrypted_text = descifrar_playfair(ciphertext_input, matrix_decrypt)
                if "Error" in decrypted_text:
                    st.error(decrypted_text)
                else:
                    st.info(f"**Texto descifrado:** `{decrypted_text}`")
            except Exception as e:
                st.error(f"Error al descifrar: {e}. Asegúrese de que la clave sea válida y el texto cifrado sea correcto.")
        else:
            st.warning("Por favor, ingrese el texto cifrado y la clave para descifrar.")

elif decryption_option == "Cargar desde un archivo":
    uploaded_file = st.file_uploader("Cargue un archivo de texto (.txt) con el mensaje cifrado:", type="txt", key="file_uploader")
    key_for_decrypt_file = st.text_input("Ingrese la clave de descifrado (debe coincidir con la clave de cifrado):", "KEYWORD", key="key_for_decrypt_file")

    if st.button("Descifrar Archivo", key="btn_decrypt_file"):
        if uploaded_file is not None and key_for_decrypt_file:
            content_from_file = uploaded_file.read().decode("utf-8").strip()
            if content_from_file:
                prepared_key_decrypt = prepare_key(key_for_decrypt_file)
                matrix_decrypt = generate_playfair_matrix(prepared_key_decrypt)
                try:
                    decrypted_text = descifrar_playfair(content_from_file, matrix_decrypt)
                    if "Error" in decrypted_text:
                        st.error(decrypted_text)
                    else:
                        st.info(f"**Texto descifrado desde archivo:** `{decrypted_text}`")
                except Exception as e:
                    st.error(f"Error al descifrar: {e}. Asegúrese de que la clave sea válida y el archivo contenga texto cifrado correcto.")
            else:
                st.error("El archivo cargado está vacío o no se pudo leer.")
        else:
            st.warning("Por favor, cargue un archivo y una clave válida para descifrar.")

st.markdown("---")
st.markdown("Una herramienta de criptografía clásica para fines educativos y demostrativos.")
