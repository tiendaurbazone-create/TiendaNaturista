"""
Script para comprimir imágenes del proyecto Corazón Natural
Reduce el tamaño manteniendo calidad aceptable para web
"""

from PIL import Image
import os
from pathlib import Path

def compress_image(input_path, output_path, quality=85, max_width=1200):
    """
    Comprime una imagen optimizándola para web
    
    Args:
        input_path: Ruta de la imagen original
        output_path: Ruta donde guardar la imagen comprimida
        quality: Calidad de compresión (1-100, recomendado 80-90)
        max_width: Ancho máximo en píxeles (1200 es ideal para web)
    """
    try:
        # Abrir imagen
        img = Image.open(input_path)
        
        # Convertir RGBA a RGB si es necesario
        if img.mode == 'RGBA':
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        
        # Redimensionar si es muy grande
        if img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
        
        # Guardar con compresión optimizada
        img.save(output_path, 'JPEG', quality=quality, optimize=True)
        
        # Calcular reducción
        original_size = os.path.getsize(input_path) / 1024
        compressed_size = os.path.getsize(output_path) / 1024
        reduction = ((original_size - compressed_size) / original_size) * 100
        
        print(f"✓ {os.path.basename(input_path)}: {original_size:.0f}KB → {compressed_size:.0f}KB ({reduction:.0f}% reducción)")
        
        return True
    except Exception as e:
        print(f"✗ Error en {os.path.basename(input_path)}: {e}")
        return False

def main():
    # Directorio de imágenes
    images_dir = Path(__file__).parent / 'imagenes'
    backup_dir = images_dir / 'backup_originales'
    
    # Crear directorio de respaldo
    backup_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("COMPRESIÓN DE IMÁGENES - CORAZÓN NATURAL")
    print("=" * 60)
    print(f"\nDirectorio: {images_dir}")
    print(f"Backup: {backup_dir}\n")
    
    # Buscar todas las imágenes PNG (excepto logo)
    png_files = [f for f in images_dir.glob('madrid*.png')]
    
    if not png_files:
        print("No se encontraron imágenes para comprimir")
        return
    
    print(f"Encontradas {len(png_files)} imágenes para comprimir\n")
    
    # Procesar cada imagen
    success_count = 0
    total_original = 0
    total_compressed = 0
    
    for png_file in png_files:
        # Calcular tamaño original
        original_size = os.path.getsize(png_file) / 1024
        total_original += original_size
        
        # Crear respaldo
        backup_path = backup_dir / png_file.name
        if not backup_path.exists():
            import shutil
            shutil.copy2(png_file, backup_path)
        
        # Comprimir (convertir PNG a JPG optimizado)
        jpg_file = png_file.with_suffix('.jpg')
        
        if compress_image(png_file, jpg_file, quality=85, max_width=1200):
            success_count += 1
            compressed_size = os.path.getsize(jpg_file) / 1024
            total_compressed += compressed_size
            
            # Eliminar PNG original (ya está en backup)
            png_file.unlink()
    
    # Resumen
    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    print(f"Imágenes procesadas: {success_count}/{len(png_files)}")
    print(f"Tamaño original: {total_original/1024:.1f} MB")
    print(f"Tamaño final: {total_compressed/1024:.1f} MB")
    print(f"Reducción total: {((total_original - total_compressed) / total_original * 100):.0f}%")
    print(f"\n✓ Originales guardados en: {backup_dir}")
    print("\nAHORA DEBES ACTUALIZAR config.js cambiando .png por .jpg")

if __name__ == '__main__':
    main()
