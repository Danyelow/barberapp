from datetime import time, timedelta
from decimal import Decimal
import random
import unicodedata

from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand
from django.utils import timezone

from barbers.models import Barber, BarberShop, HaircutType, Offer
from clients.models import Client
from reservations.models import Reservation


def slugify(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode()
    return '-'.join(value.lower().replace('&', 'y').split())


# Fotos reales (Wikimedia Commons), solo para demo/presentación.
IMG1 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbershop_In_Iran_-_Barber,_Hairdresser_20.jpg?width=900'
IMG2 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbershop_In_Iran_-_Barber,_Hairdresser_11.jpg?width=900'
IMG3 = 'https://commons.wikimedia.org/wiki/Special:FilePath/The_hairdresser_01.jpg?width=900'
IMG4 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Haircut_or_hair_Salon_From_Iran-_Canon_Photography-_Mostafa_Meraji-_fashion_Photo_05.jpg?width=900'
IMG5 = 'https://commons.wikimedia.org/wiki/Special:FilePath/India_-_Varanasi_hairdresser_-_0463.jpg?width=900'
IMG6 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Shelve_with_various_hair_colours_(hair_dyes)_in_a_hairdresser_shop_in_Germany_(2023).jpg?width=900'
IMG7 = 'https://commons.wikimedia.org/wiki/Special:FilePath/A_hairdresser_gives_a_haircut_at_Abdulqadir_Abdul%27s_newly_opened_barber_shop_in_Mogadishu,_Somalia,_on_January_20._AU_UN_IST_PHOTO_-_Tobin_Jones_(12084960333).jpg?width=900'
IMG8 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Barber_Shop.jpg?width=900'
IMG9 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon_de_coiffure.jpg?width=900'
IMG10 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon.jpg?width=900'
IMG11 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Frisoerin_(fcm).jpg?width=900'
IMG12 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Haircut.jpg?width=900'
IMG13 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbearia.jpg?width=900'
IMG14 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbershop.jpg?width=900'
IMG15 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Hairdresser.jpg?width=900'
IMG16 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon_de_coiffure.jpg?width=900'
IMG17 = 'https://commons.wikimedia.org/wiki/Special:FilePath/Peluqueria.jpg?width=900'

SHOPS = [
    {
        'name': 'Barbería Triana', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Calle Betis, 42, Triana', 'lat': 37.3839, 'lng': -6.0028,
        'rating': '4.9', 'reviews': 248, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbershop_in_Zaragoza_-_panoramio.jpg?width=900',
        'description': 'Especialidad en cortes clásicos y afeitado a navaja. Barbería de barrio a orillas del Guadalquivir.',
        'phone': '+34 954 12 34 56', 'tags': 'Especialidad: navaja,Corte clásico,Fade',
        'opens': time(10, 0), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte clásico', 'Tijera y máquina, lavado y peinado', '18', 30, False),
            ('Fade y textura', 'Degradado a máquina y acabado con textura', '25', 45, False),
            ('Afeitado a navaja', 'Toalla caliente, aceites y after-shave', '20', 30, True),
            ('Corte infantil', 'Hasta 12 años, con paciencia extra', '14', 25, False),
        ],
        'barbers': [('Mateo Ruiz', 'Clásico y navaja', '4.9', 12), ('Andrés Vidal', 'Fade', '4.8', 7), ('Nuria Sanz', 'Barba y perfilado', '5.0', 5)],
    },
    {
        'name': 'Barbería La Giralda', 'city': 'Sevilla', 'shop_type': 'unisex',
        'address': 'Calle Mateos Gago, 12, Santa Cruz', 'lat': 37.3862, 'lng': -5.9906,
        'rating': '4.7', 'reviews': 156, 'price_level': 3, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Har%C3%ADa_-_Calle_la_Longuera_01_ies.jpg?width=900',
        'description': 'Especialidad en degradados skin fade y color. Estudio junto a la Giralda con reserva previa.',
        'phone': '+34 954 77 88 99', 'tags': 'Especialidad: skin fade,Color,Diseño',
        'opens': time(11, 0), 'closes': time(21, 0), 'closed_days': '0,1',
        'services': [
            ('Giralda Signature', 'Corte a medida con lavado y styling', '28', 45, False),
            ('Skin fade', 'Degradado a piel con acabado a navaja', '24', 40, False),
            ('Color / platinado', 'Decoloración y tono personalizado', '55', 90, False),
            ('Arreglo de barba', 'Diseño y perfilado con toalla caliente', '16', 25, True),
        ],
        'barbers': [('Lucas Vega', 'Skin fade', '4.8', 9), ('Inés Ferrer', 'Color y textura', '4.7', 6)],
    },
    {
        'name': 'Peluquería La Torre del Oro', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Paseo de Colón, 8, El Arenal', 'lat': 37.3828, 'lng': -5.9971,
        'rating': '4.6', 'reviews': 312, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Perruqueria_Buades.jpg?width=900',
        'description': 'Especialidad en peinados de invitada y recogidos. Peluquería luminosa junto al río.',
        'phone': '+34 954 45 67 89', 'tags': 'Especialidad: recogidos,Corte femenino,Mechas',
        'opens': time(9, 30), 'closes': time(20, 0), 'closed_days': '0',
        'services': [
            ('Corte y peinado', 'Corte, lavado y secado con acabado natural', '20', 40, False),
            ('Color y mechas', 'Coloración completa o mechas con diagnóstico previo', '48', 90, False),
            ('Recogido de invitada', 'Peinado de fiesta o boda con fijación duradera', '32', 50, False),
        ],
        'barbers': [('Sara Ortiz', 'Corte femenino', '4.8', 8), ('Marta Rivas', 'Mechas', '4.7', 6), ('Laura Peña', 'Recogidos', '4.6', 5)],
    },
    {
        'name': 'Barbería El Arenal', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Calle Adriano, 21, El Arenal', 'lat': 37.3852, 'lng': -5.9973,
        'rating': '4.8', 'reviews': 189, 'price_level': 3, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/La_Alberca_-_barber%C3%ADa_Iv%C3%A1n_G%C3%B3mez_Mart%C3%ADn.jpg?width=900',
        'description': 'Especialidad en rituales de afeitado premium. Club de barbería cerca de la Maestranza.',
        'phone': '+34 954 33 44 55', 'tags': 'Especialidad: afeitado premium,Club,Navaja',
        'opens': time(10, 0), 'closes': time(20, 0), 'closed_days': '0',
        'services': [
            ('The Club Cut', 'Corte, lavado, masaje y styling', '45', 60, False),
            ('Ritual de afeitado', 'Afeitado completo en 45 minutos', '38', 45, True),
            ('Escultura de barba', 'Diseño con navaja y aceites', '26', 30, True),
        ],
        'barbers': [('Gonzalo Prieto', 'Master barber', '5.0', 15), ('Clara Ibáñez', 'Ritual de afeitado', '4.9', 8)],
    },
    {
        'name': 'Peluquería Santa Cruz', 'city': 'Sevilla', 'shop_type': 'unisex',
        'address': 'Calle San Fernando, 24, Santa Cruz', 'lat': 37.3836, 'lng': -5.9918,
        'rating': '4.5', 'reviews': 97, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/T%C3%ADas_-_Calle_Libertad_05_ies.jpg?width=900',
        'description': 'Especialidad en método curly y cuidado de rizos. Espacio moderno en pleno centro.',
        'phone': '+34 954 22 11 00', 'tags': 'Especialidad: rizos,Texturas,Moderno',
        'opens': time(10, 30), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte texturizado', 'Para pelo liso o con movimiento', '23', 40, False),
            ('Método rizos', 'Corte en seco y definición', '32', 60, False),
            ('Color y brillo', 'Coloración suave y tratamiento de brillo', '45', 75, False),
        ],
        'barbers': [('Alba Márquez', 'Rizos', '4.7', 6), ('Hugo Leal', 'Texturas', '4.4', 5)],
    },
    {
        'name': 'Barbería Macarena', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Calle Feria, 105, Macarena', 'lat': 37.3984, 'lng': -5.9912,
        'rating': '4.4', 'reviews': 74, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Murcia_-_Barber_Moustache.jpg?width=900',
        'description': 'Especialidad en cortes tradicionales de barbería. Precios de barrio y trato familiar en la Macarena.',
        'phone': '+34 954 55 66 77', 'tags': 'Especialidad: corte tradicional,Barrio,Económico',
        'opens': time(9, 0), 'closes': time(19, 30), 'closed_days': '0',
        'services': [
            ('Corte de siempre', 'Máquina, tijera y peine', '14', 30, False),
            ('Barba', 'Recorte y perfilado', '9', 20, True),
            ('Pack padre e hijo', 'Dos cortes seguidos', '22', 55, False),
        ],
        'barbers': [('Julián Ramos', 'Clásico', '4.4', 22), ('Vera Costa', 'Familia', '4.6', 2)],
    },
    {
        'name': 'Peluquería Los Remedios', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Calle Asunción, 12, Los Remedios', 'lat': 37.3775, 'lng': -5.9970,
        'rating': '4.7', 'reviews': 143, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/The_hairdresser_01.jpg?width=900',
        'description': 'Especialidad en tratamientos capilares y color respetuoso. Equipo cercano en Los Remedios.',
        'phone': '+34 954 28 31 42', 'tags': 'Especialidad: tratamientos,Rizos,Color',
        'opens': time(10, 0), 'closes': time(20, 0), 'closed_days': '0',
        'services': [
            ('Corte femenino', 'Corte personalizado con lavado y secado', '22', 45, False),
            ('Método rizos', 'Corte en seco, definición y difusión', '34', 65, False),
            ('Tratamiento reparador', 'Diagnóstico, mascarilla y masaje capilar', '28', 40, False),
        ],
        'barbers': [('Marta Salas', 'Rizos', '4.8', 10), ('Elena Ponce', 'Color', '4.6', 7), ('Claudia Vega', 'Tratamientos', '4.7', 4)],
    },
    {
        'name': 'Barbería Nervión', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Calle Luis Montoto, 48, Nervión', 'lat': 37.3885, 'lng': -5.9748,
        'rating': '4.5', 'reviews': 118, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barberia.jpg?width=900',
        'description': 'Especialidad en degradados rápidos y limpios. Barbería práctica para el día a día en Nervión.',
        'phone': '+34 954 61 72 83', 'tags': 'Especialidad: degradados,Fade,Clásico',
        'opens': time(9, 30), 'closes': time(20, 0), 'closed_days': '0',
        'services': [
            ('Corte de barrio', 'Corte a tijera y máquina', '16', 30, False),
            ('Degradado', 'Fade limpio con acabado personalizado', '21', 35, False),
            ('Recorte de barba', 'Perfilado y acabado con aceite', '10', 20, True),
        ],
        'barbers': [('Iván Castro', 'Fade', '4.5', 8), ('Diego Romero', 'Clásico', '4.4', 5)],
    },
    {
        'name': 'Peluquería Alameda', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Alameda de Hércules, 30, Alameda', 'lat': 37.3978, 'lng': -5.9956,
        'rating': '4.8', 'reviews': 201, 'price_level': 3, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Frisoerin_(fcm).jpg?width=900',
        'description': 'Especialidad en balayage y color de alta gama. Estudio creativo en la Alameda.',
        'phone': '+34 954 90 11 22', 'tags': 'Especialidad: balayage,Color,Novias',
        'opens': time(10, 0), 'closes': time(21, 0), 'closed_days': '0',
        'services': [
            ('Corte y styling', 'Corte personalizado con lavado y peinado', '25', 50, False),
            ('Color completo', 'Coloración personalizada y tratamiento', '55', 100, False),
            ('Mechas y balayage', 'Iluminación a medida con acabado natural', '70', 120, False),
        ],
        'barbers': [('Carmen Ríos', 'Color', '4.9', 14), ('Paula Aranda', 'Mechas', '4.8', 9), ('Lucía Herrero', 'Balayage', '4.7', 5)],
    },
    {
        'name': 'Peluquería La Cartuja', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Calle Marie Curie, 12, La Cartuja', 'lat': 37.3988, 'lng': -6.0103,
        'rating': '4.4', 'reviews': 89, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Shelve_with_various_hair_colours_(hair_dyes)_in_a_hairdresser_shop_in_Germany_(2023).jpg?width=900',
        'description': 'Especialidad en definición de rizos naturales. Peluquería tranquila con precios cuidados.',
        'phone': '+34 954 46 57 68', 'tags': 'Especialidad: rizos naturales,Corte femenino,Económico',
        'opens': time(9, 30), 'closes': time(19, 30), 'closed_days': '0',
        'services': [
            ('Corte femenino', 'Corte, lavado y secado', '18', 40, False),
            ('Definición de rizos', 'Corte en seco y definición', '30', 60, False),
            ('Hidratación profunda', 'Mascarilla y masaje capilar', '25', 35, False),
        ],
        'barbers': [('Noelia Santos', 'Corte femenino', '4.4', 11), ('Andrea Gil', 'Rizos', '4.5', 6), ('Marina Solís', 'Color suave', '4.5', 3)],
    },
    {
        'name': 'Barbería San Bernardo', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Calle Enramadilla, 18, San Bernardo', 'lat': 37.3782, 'lng': -5.9832,
        'rating': '4.6', 'reviews': 132, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barber%C3%ADa.jpg?width=900',
        'description': 'Especialidad en arreglos de barba y perfilado. Barbería moderna cerca de la estación.',
        'phone': '+34 954 41 22 33', 'tags': 'Especialidad: barba,Perfilado,Moderno',
        'opens': time(10, 0), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte moderno', 'Corte actual con lavado y acabado', '22', 35, False),
            ('Perfilado de barba', 'Diseño y perfilado con navaja', '14', 25, True),
            ('Corte + barba', 'Pack completo de corte y barba', '32', 55, True),
        ],
        'barbers': [('Sergio Luna', 'Barba', '4.7', 9), ('Mario Peña', 'Cortes modernos', '4.5', 4)],
    },
    {
        'name': 'Peluquería Porvenir', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Avenida de la Borbolla, 45, El Porvenir', 'lat': 37.3736, 'lng': -5.9869,
        'rating': '4.7', 'reviews': 164, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Frisoerin_(fcm).jpg?width=900',
        'description': 'Especialidad en alisados y tratamientos de keratina. Salón familiar en el Porvenir.',
        'phone': '+34 954 63 84 75', 'tags': 'Especialidad: keratina,Alisado,Tratamientos',
        'opens': time(9, 30), 'closes': time(20, 0), 'closed_days': '0,1',
        'services': [
            ('Corte y peinado', 'Corte con lavado y brushing', '24', 45, False),
            ('Alisado de keratina', 'Tratamiento alisador y reparador', '90', 150, False),
            ('Hidratación', 'Tratamiento nutritivo profundo', '30', 40, False),
        ],
        'barbers': [('Lola Herrera', 'Keratina', '4.8', 13), ('Patricia Mora', 'Color', '4.6', 7), ('Elena Ruiz', 'Peinados', '4.6', 5)],
    },
    {
        'name': 'Barbería Reina Mercedes', 'city': 'Sevilla', 'shop_type': 'unisex',
        'address': 'Avenida Reina Mercedes, 31, Heliópolis', 'lat': 37.3608, 'lng': -5.9862,
        'rating': '4.5', 'reviews': 210, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Peluqueria.jpg?width=900',
        'description': 'Especialidad en cortes rápidos para estudiantes y trabajadores. Ambiente joven junto al campus.',
        'phone': '+34 954 55 20 10', 'tags': 'Especialidad: cortes rápidos,Económico,Unisex',
        'opens': time(9, 0), 'closes': time(21, 0), 'closed_days': '0',
        'services': [
            ('Corte rápido', 'Corte práctico con acabado limpio', '12', 20, False),
            ('Corte y lavado', 'Corte, lavado y peinado', '16', 30, False),
            ('Arreglo barba', 'Perfilado rápido de barba', '8', 15, True),
        ],
        'barbers': [('David Ríos', 'Cortes rápidos', '4.5', 6), ('Nerea Campos', 'Color', '4.4', 3)],
    },
    {
        'name': 'Peluquería Bermejales', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Calle Avenida de Alemania, 9, Bermejales', 'lat': 37.3469, 'lng': -5.9843,
        'rating': '4.6', 'reviews': 98, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon.jpg?width=900',
        'description': 'Especialidad en mechas babylights y rubios naturales. Salón luminoso en Bermejales.',
        'phone': '+34 954 70 40 11', 'tags': 'Especialidad: babylights,Rubios,Mechas',
        'opens': time(10, 0), 'closes': time(20, 0), 'closed_days': '0,1',
        'services': [
            ('Babylights', 'Mechas finas para un rubio natural', '65', 120, False),
            ('Corte y secado', 'Corte femenino con brushing', '22', 45, False),
            ('Matiz rubio', 'Corrección de tono y brillo', '30', 40, False),
        ],
        'barbers': [('Cristina Vela', 'Babylights', '4.8', 11), ('Miriam Soto', 'Rubios', '4.5', 5), ('Natalia Cruz', 'Color', '4.5', 4)],
    },
    {
        'name': 'Barbería San Pablo', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Avenida de la Cruz Roja, 8, San Pablo', 'lat': 37.3967, 'lng': -5.9603,
        'rating': '4.3', 'reviews': 77, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/175_The_Barber_Shop,_costa_de_la_Pols_5_(Palma).jpg?width=900',
        'description': 'Especialidad en cortes infantiles y familiares. Barbería cercana con buen precio en San Pablo.',
        'phone': '+34 954 35 18 62', 'tags': 'Especialidad: corte infantil,Familiar,Barrio',
        'opens': time(9, 0), 'closes': time(19, 0), 'closed_days': '0',
        'services': [
            ('Corte adulto', 'Corte clásico o moderno', '13', 25, False),
            ('Corte infantil', 'Para niños, con calma y cuidado', '10', 20, False),
            ('Barba sencilla', 'Recorte y limpieza', '8', 15, True),
        ],
        'barbers': [('Antonio Rey', 'Infantil', '4.5', 18), ('Fran Lozano', 'Clásico', '4.2', 3)],
    },
    {
        'name': 'Peluquería San Jerónimo', 'city': 'Sevilla', 'shop_type': 'unisex',
        'address': 'Calle Ingeniero de la Cierva, 22, San Jerónimo', 'lat': 37.4254, 'lng': -5.9806,
        'rating': '4.5', 'reviews': 105, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon_de_coiffure.jpg?width=900',
        'description': 'Especialidad en color fantasía y cambios de look. Peluquería creativa en San Jerónimo.',
        'phone': '+34 954 51 73 29', 'tags': 'Especialidad: color fantasía,Creativo,Unisex',
        'opens': time(10, 0), 'closes': time(20, 30), 'closed_days': '0,1',
        'services': [
            ('Corte creativo', 'Corte personalizado con asesoramiento', '24', 45, False),
            ('Color fantasía', 'Colores vivos y personalizados', '60', 120, False),
            ('Arreglo de barba', 'Perfilado y diseño', '12', 20, True),
        ],
        'barbers': [('Tania Crespo', 'Color fantasía', '4.7', 8), ('Rubén Marín', 'Corte urbano', '4.4', 5)],
    },
    {
        'name': 'Barbería Montequinto', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Avenida de Europa, 14, Montequinto', 'lat': 37.3472, 'lng': -5.9341,
        'rating': '4.7', 'reviews': 156, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barber_Shop.jpg?width=900',
        'description': 'Especialidad en fade con diseño y líneas. Barbería con estilo urbano en Montequinto.',
        'phone': '+34 955 12 34 90', 'tags': 'Especialidad: diseño y líneas,Fade,Urbano',
        'opens': time(10, 0), 'closes': time(21, 0), 'closed_days': '0',
        'services': [
            ('Fade con diseño', 'Degradado con línea o diseño sencillo', '28', 45, False),
            ('Corte urbano', 'Corte moderno con textura', '20', 35, False),
            ('Barba premium', 'Perfilado, aceite y toalla caliente', '16', 25, True),
        ],
        'barbers': [('Kevin Duarte', 'Diseño', '4.8', 6), ('Ã“scar Benítez', 'Fade', '4.6', 7)],
    },
    {
        'name': 'Peluquería Plaza de Armas', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Calle Marqués de Paradas, 36, Centro', 'lat': 37.3914, 'lng': -6.0034,
        'rating': '4.6', 'reviews': 143, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Hairdresser.jpg?width=900',
        'description': 'Especialidad en cortes bob y media melena. Peluquería elegante cerca de Plaza de Armas.',
        'phone': '+34 954 90 45 67', 'tags': 'Especialidad: corte bob,Media melena,Elegante',
        'opens': time(9, 30), 'closes': time(20, 0), 'closed_days': '0',
        'services': [
            ('Corte bob', 'Bob clásico o moderno con acabado', '26', 45, False),
            ('Brushing', 'Lavado y peinado profesional', '18', 30, False),
            ('Color natural', 'Color suave y brillante', '44', 80, False),
        ],
        'barbers': [('Beatriz Cano', 'Corte bob', '4.7', 12), ('Lucía Parra', 'Color', '4.5', 6), ('Irene Mora', 'Peinado', '4.6', 4)],
    },
    {
        'name': 'Barbería Los Bermejales Club', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Calle Goya, 5, Bermejales', 'lat': 37.3495, 'lng': -5.9802,
        'rating': '4.8', 'reviews': 119, 'price_level': 3, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbershop.jpg?width=900',
        'description': 'Especialidad en grooming masculino completo. Experiencia premium con cita reservada.',
        'phone': '+34 954 71 33 55', 'tags': 'Especialidad: grooming premium,Premium,Barba',
        'opens': time(10, 0), 'closes': time(20, 30), 'closed_days': '0,1',
        'services': [
            ('Grooming completo', 'Corte, barba, cejas y masaje', '50', 70, False),
            ('Corte ejecutivo', 'Corte clásico con acabado impecable', '30', 40, False),
            ('Barba deluxe', 'Ritual de barba con productos premium', '24', 35, True),
        ],
        'barbers': [('Héctor Valdés', 'Grooming', '4.9', 10), ('Pablo Núñez', 'Corte clásico', '4.7', 8)],
    },
    {
        'name': 'Peluquería Nervión Este', 'city': 'Sevilla', 'shop_type': 'unisex',
        'address': 'Calle Luis de Morales, 12, Nervión', 'lat': 37.3852, 'lng': -5.9682,
        'rating': '4.4', 'reviews': 91, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon.jpg?width=900',
        'description': 'Especialidad en peinados y ondas para eventos. Salón versátil para toda la familia.',
        'phone': '+34 954 57 21 08', 'tags': 'Especialidad: ondas y eventos,Unisex,Peinados',
        'opens': time(9, 30), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte unisex', 'Corte para cualquier estilo', '20', 35, False),
            ('Ondas y peinado', 'Ondas suaves o peinado de evento', '28', 50, False),
            ('Arreglo barba', 'Perfilado sencillo', '10', 20, True),
        ],
        'barbers': [('Julia Ferrer', 'Peinados', '4.5', 9), ('Manuel Soria', 'Corte unisex', '4.3', 6)],
    },
    {
        'name': 'Peluquería Triana Color', 'city': 'Sevilla', 'shop_type': 'mujeres',
        'address': 'Calle San Jacinto, 55, Triana', 'lat': 37.3865, 'lng': -6.0059,
        'rating': '4.7', 'reviews': 178, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Aguilar_de_Campoo_-_Patrimonio_gr%C3%A1fico_11.jpg?width=900',
        'description': 'Especialidad en coloración vegana y cuidado natural. Peluquería consciente en Triana.',
        'phone': '+34 954 33 90 22', 'tags': 'Especialidad: color vegano,Natural,Color',
        'opens': time(10, 0), 'closes': time(20, 0), 'closed_days': '0,1',
        'services': [
            ('Color vegano', 'Coloración sin amoniaco con productos veganos', '52', 90, False),
            ('Corte natural', 'Corte con productos naturales y secado', '24', 45, False),
            ('Tratamiento botánico', 'Nutrición capilar con extractos vegetales', '32', 40, False),
        ],
        'barbers': [('Rosa Medina', 'Color vegano', '4.8', 10), ('Celeste Vega', 'Tratamientos', '4.6', 4), ('Alba Torres', 'Color natural', '4.7', 5)],
    },
    {
        'name': 'Barbería Sevilla Este', 'city': 'Sevilla', 'shop_type': 'hombres',
        'address': 'Avenida de las Ciencias, 20, Sevilla Este', 'lat': 37.4042, 'lng': -5.9136,
        'rating': '4.4', 'reviews': 86, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbearia.jpg?width=900',
        'description': 'Especialidad en cortes deportivos y desvanecidos bajos. Barbería moderna en Sevilla Este.',
        'phone': '+34 954 68 10 44', 'tags': 'Especialidad: corte deportivo,Fade,Barrio',
        'opens': time(9, 30), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte deportivo', 'Corte corto y cómodo para el día a día', '14', 25, False),
            ('Low fade', 'Degradado bajo con acabado limpio', '19', 35, False),
            ('Arreglo barba', 'Recorte y perfilado', '10', 20, True),
        ],
        'barbers': [('Jorge Carmona', 'Deportivos', '4.4', 5), ('Adrián Vílchez', 'Fade', '4.5', 3)],
    },
    # Madrid
    {
        'name': 'Barbería Malasaña', 'city': 'Madrid', 'shop_type': 'hombres',
        'address': 'Calle del Pez, 18, Malasaña', 'lat': 40.4253, 'lng': -3.7054,
        'rating': '4.7', 'reviews': 163, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Barbershop_in_Zaragoza_-_panoramio.jpg?width=900',
        'description': 'Especialidad en fades modernos y barbería urbana. Ambiente joven en el centro de Malasaña.',
        'phone': '+34 910 11 22 33', 'tags': 'Especialidad: fade moderno,Urbano,Barba',
        'opens': time(10, 0), 'closes': time(21, 0), 'closed_days': '0',
        'services': [
            ('Fade moderno', 'Degradado con textura y acabado', '22', 35, False),
            ('Corte clásico', 'Tijera y máquina', '18', 30, False),
            ('Arreglo de barba', 'Perfilado con navaja', '14', 20, True),
        ],
        'barbers': [('Hugo Martín', 'Fade', '4.8', 7), ('Leo Sánchez', 'Barba', '4.6', 4)],
    },
    {
        'name': 'Peluquería Salamanca Style', 'city': 'Madrid', 'shop_type': 'mujeres',
        'address': 'Calle de Goya, 45, Salamanca', 'lat': 40.4252, 'lng': -3.6745,
        'rating': '4.8', 'reviews': 220, 'price_level': 3, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Alcantarilla_-_Patrimomio_gr%C3%A1fico_07.jpg?width=900',
        'description': 'Especialidad en color y mechas premium. Salón elegante en el barrio de Salamanca.',
        'phone': '+34 915 44 33 22', 'tags': 'Especialidad: color premium,Mechas,Lujo',
        'opens': time(10, 0), 'closes': time(20, 0), 'closed_days': '0,1',
        'services': [
            ('Color premium', 'Coloración personalizada con diagnóstico', '60', 100, False),
            ('Mechas balayage', 'Balayage natural y luminoso', '75', 120, False),
            ('Corte y peinado', 'Corte con lavado y brushing', '35', 50, False),
        ],
        'barbers': [('Lucía Bravo', 'Color', '4.9', 15), ('Ana Beltrán', 'Mechas', '4.7', 9), ('Marta León', 'Corte y estilo', '4.8', 7)],
    },
    {
        'name': 'Barbería Lavapiés', 'city': 'Madrid', 'shop_type': 'unisex',
        'address': 'Calle de Lavapiés, 30, Lavapiés', 'lat': 40.4087, 'lng': -3.7010,
        'rating': '4.5', 'reviews': 98, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon_de_coiffure.jpg?width=900',
        'description': 'Especialidad en cortes creativos y color alternativo. Espacio inclusivo y multicultural.',
        'phone': '+34 910 55 66 77', 'tags': 'Especialidad: corte creativo,Color alternativo,Inclusivo',
        'opens': time(10, 0), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte creativo', 'Corte personalizado con estilo libre', '20', 40, False),
            ('Color alternativo', 'Colores vivos y fantasía', '45', 90, False),
            ('Arreglo barba', 'Perfilado y cuidado', '12', 20, True),
        ],
        'barbers': [('Sam Roldán', 'Creativo', '4.6', 5), ('Noa Torres', 'Color', '4.5', 4)],
    },
    {
        'name': 'Peluquería Chamberí Clásica', 'city': 'Madrid', 'shop_type': 'mujeres',
        'address': 'Calle de Ponzano, 12, Chamberí', 'lat': 40.4412, 'lng': -3.6987,
        'rating': '4.6', 'reviews': 134, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Har%C3%ADa_-_Calle_la_Longuera_01_ies.jpg?width=900',
        'description': 'Especialidad en recogidos y peinados para eventos. Peluquería de confianza en Chamberí.',
        'phone': '+34 915 22 11 88', 'tags': 'Especialidad: recogidos,Eventos,Peinados',
        'opens': time(9, 30), 'closes': time(19, 30), 'closed_days': '0,1',
        'services': [
            ('Recogido evento', 'Peinado para bodas y eventos', '40', 60, False),
            ('Corte y peinado', 'Corte clásico con secado', '24', 45, False),
            ('Tratamiento brillo', 'Hidratación y brillo', '28', 35, False),
        ],
        'barbers': [('Teresa Gil', 'Recogidos', '4.7', 11), ('Marina López', 'Corte', '4.5', 6), ('Carmen Díaz', 'Color', '4.6', 8)],
    },
    # Barcelona
    {
        'name': 'Barbería Gràcia', 'city': 'Barcelona', 'shop_type': 'hombres',
        'address': 'Carrer de Verdi, 24, Gràcia', 'lat': 41.4036, 'lng': 2.1567,
        'rating': '4.8', 'reviews': 175, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Lorca_-_Patrimonio_gr%C3%A1fico_07.jpg?width=900',
        'description': 'Especialidad en cortes clásicos con toque mediterráneo. Barbería con personalidad en Gràcia.',
        'phone': '+34 932 10 20 30', 'tags': 'Especialidad: corte clásico mediterráneo,Barba,Clásico',
        'opens': time(10, 0), 'closes': time(20, 30), 'closed_days': '0',
        'services': [
            ('Corte mediterráneo', 'Corte clásico con acabado natural', '21', 35, False),
            ('Afeitado navaja', 'Afeitado tradicional con toalla', '18', 30, True),
            ('Corte + barba', 'Pack completo', '34', 55, True),
        ],
        'barbers': [('Pau Soler', 'Clásico', '4.9', 10), ('Marc Vila', 'Navaja', '4.7', 6)],
    },
    {
        'name': 'Peluquería Eixample', 'city': 'Barcelona', 'shop_type': 'mujeres',
        'address': "Carrer d'Aragó, 210, Eixample", 'lat': 41.3918, 'lng': 2.1649,
        'rating': '4.7', 'reviews': 190, 'price_level': 3, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/T%C3%ADas_-_Calle_Libertad_05_ies.jpg?width=900',
        'description': 'Especialidad en balayage y rubios. Salón moderno y luminoso en el Eixample.',
        'phone': '+34 934 55 66 77', 'tags': 'Especialidad: balayage,Rubios,Moderno',
        'opens': time(9, 30), 'closes': time(20, 0), 'closed_days': '0,1',
        'services': [
            ('Balayage', 'Técnica de iluminación natural', '72', 120, False),
            ('Corte y estilo', 'Corte con asesoramiento de imagen', '30', 45, False),
            ('Tratamiento nutritivo', 'Hidratación profunda', '32', 40, False),
        ],
        'barbers': [('Laia Puig', 'Balayage', '4.8', 12), ('Gemma Roig', 'Corte', '4.6', 7), ('Sonia Martí', 'Tratamientos', '4.7', 6)],
    },
    {
        'name': 'Barbería El Born', 'city': 'Barcelona', 'shop_type': 'unisex',
        'address': 'Carrer del Rec, 15, El Born', 'lat': 41.3847, 'lng': 2.1834,
        'rating': '4.6', 'reviews': 142, 'price_level': 2, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/Salon.jpg?width=900',
        'description': 'Especialidad en estilos urbanos y textura. Barbería y peluquería creativa en El Born.',
        'phone': '+34 933 19 28 37', 'tags': 'Especialidad: textura urbana,Unisex,Creativo',
        'opens': time(10, 0), 'closes': time(21, 0), 'closed_days': '0',
        'services': [
            ('Corte textura', 'Corte con textura y movimiento', '24', 40, False),
            ('Fade urbano', 'Degradado con estilo urbano', '22', 35, False),
            ('Color creativo', 'Toques de color personalizados', '50', 90, False),
        ],
        'barbers': [('Arnau Font', 'Textura', '4.7', 8), ('Núria Pons', 'Color', '4.5', 5)],
    },
    {
        'name': 'Peluquería Sants', 'city': 'Barcelona', 'shop_type': 'mujeres',
        'address': 'Carrer de Sants, 78, Sants', 'lat': 41.3755, 'lng': 2.1408,
        'rating': '4.5', 'reviews': 110, 'price_level': 1, 'cover': 'https://commons.wikimedia.org/wiki/Special:FilePath/T%C3%ADas_-_Calle_Libertad_05_ies.jpg?width=900',
        'description': 'Especialidad en alisados y cuidado capilar. Peluquería de barrio con precios accesibles.',
        'phone': '+34 934 11 00 55', 'tags': 'Especialidad: alisado,Cuidado capilar,Económico',
        'opens': time(9, 0), 'closes': time(20, 0), 'closed_days': '0',
        'services': [
            ('Alisado', 'Alisado con tratamiento protector', '55', 120, False),
            ('Corte y secado', 'Corte femenino con secado', '18', 40, False),
            ('Hidratación', 'Mascarilla y masaje capilar', '20', 30, False),
        ],
        'barbers': [('Montse Riera', 'Alisado', '4.6', 14), ('Clara Bosch', 'Corte', '4.4', 6), ('Eva Navarro', 'Hidratación', '4.5', 4)],
    },
]

OFFER_TEMPLATES = {
    'hombres': [
        ('20 % en tu primer corte', 'Descuento válido de lunes a jueves. Preséntalo al llegar.', 20),
        ('15 % en degradados', 'Incluye lavado y acabado. No acumulable con otras promociones.', 15),
        ('10 % en corte y lavado', 'Reserva el corte con lavado y ahorra en el total.', 10),
    ],
    'mujeres': [
        ('20 % en tu primer corte', 'Descuento válido de martes a jueves con cita previa.', 20),
        ('15 % en color o mechas', 'Incluye diagnóstico previo del cabello. Sujeto a disponibilidad.', 15),
        ('10 % en tratamientos', 'Hidratación o reparación capilar. No acumulable con otras ofertas.', 10),
    ],
    'unisex': [
        ('15 % en cualquier corte', 'Válido para nuevos clientes de lunes a jueves.', 15),
        ('20 % en color', 'Incluye lavado y peinado final. Con cita previa.', 20),
        ('10 % en tu primera visita', 'Muéstralo al llegar a la peluquería.', 10),
    ],
}


class Command(BaseCommand):
    help = 'Crea las peluquerías, servicios, profesionales, ofertas y cuentas de demostración.'

    def handle(self, *args, **options):
        shops_created = 0
        services_created = 0
        barbers_created = 0
        offers_created = 0

        for index, item in enumerate(SHOPS):
            shop, created = BarberShop.objects.update_or_create(
                name=item['name'],
                defaults={
                    'shop_type': item['shop_type'],
                    'city': item.get('city', 'Sevilla'),
                    'address': item['address'],
                    'phone': item['phone'],
                    'description': item['description'],
                    'location': Point(item['lng'], item['lat'], srid=4326),
                    'opening_time': item['opens'],
                    'closing_time': item['closes'],
                    'closed_days': item['closed_days'],
                    'cover_url': item['cover'],
                    'rating': Decimal(item['rating']),
                    'reviews': item['reviews'],
                    'price_level': item['price_level'],
                    'tags': item['tags'],
                },
            )
            shops_created += int(created)

            for service_name, description, price, duration, only_for_men in item['services']:
                _, service_created = HaircutType.objects.update_or_create(
                    shop=shop,
                    name=service_name,
                    defaults={
                        'description': description,
                        'price': Decimal(price),
                        'duration_minutes': duration,
                        'only_for_men': only_for_men,
                    },
                )
                services_created += int(service_created)

            for barber_name, speciality, rating, years in item['barbers']:
                demo = index == 0 and barber_name == 'Mateo Ruiz'
                email = 'barbero@barberapp.dev' if demo else (
                    f'{slugify(barber_name)}.{slugify(item["name"])}@barberapp.dev'
                )
                parts = barber_name.split()
                barber, barber_created = Barber.objects.update_or_create(
                    email=email,
                    defaults={
                        'username': email,
                        'first_name': parts[0],
                        'last_name': ' '.join(parts[1:]),
                        'shop': shop,
                        'phone': '',
                        'bio': f'Profesional de {item["name"]}.',
                        'speciality': speciality,
                        'rating': Decimal(rating),
                        'years_experience': years,
                        'is_active': True,
                    },
                )
                if barber_created:
                    barber.set_unusable_password()
                    barber.save(update_fields=['password'])
                if demo:
                    barber.set_password('123456')
                    barber.save(update_fields=['password'])
                barbers_created += int(barber_created)

        if not Offer.objects.exists():
            rng = random.Random(20261111)
            demo_shops = list(BarberShop.objects.filter(name__in=[item['name'] for item in SHOPS]))
            for shop in rng.sample(demo_shops, min(4, len(demo_shops))):
                title, description, discount = rng.choice(OFFER_TEMPLATES[shop.shop_type])
                Offer.objects.create(
                    shop=shop, title=title, description=description,
                    discount_percent=discount,
                    valid_until=timezone.localdate() + timedelta(days=rng.randint(30, 60)),
                )
                offers_created += 1

        demo_client, _ = Client.objects.update_or_create(
            email='cliente@barberapp.dev',
            defaults={
                'username': 'cliente@barberapp.dev',
                'first_name': 'Lucía', 'last_name': 'Gómez',
                'phone': '+34 600 111 222',
                'gender': Client.Gender.WOMAN, 'is_active': True,
            },
        )
        demo_client.set_password('123456')
        demo_client.save(update_fields=['password'])

        demo_barber = Barber.objects.get(email='barbero@barberapp.dev')
        shop = demo_barber.shop
        service = HaircutType.objects.get(shop=shop, name='Fade y textura')
        service_two = HaircutType.objects.get(shop=shop, name='Corte clásico')
        today = timezone.localdate()

        reservations = [
            (today + timedelta(days=1), time(17, 0), service, Reservation.Status.CONFIRMED),
            (today + timedelta(days=3), time(11, 30), service_two, Reservation.Status.PENDING),
        ]
        reservations_created = 0
        for day, hour, haircut, status_value in reservations:
            _, created = Reservation.objects.get_or_create(
                client=demo_client, barber=demo_barber, date=day, time=hour,
                defaults={
                    'shop': shop, 'haircut_type': haircut,
                    'status': status_value, 'notes': 'Reserva de demostración.',
                },
            )
            reservations_created += int(created)

        self.stdout.write(self.style.SUCCESS(
            'Datos de demo listos: '
            f'{BarberShop.objects.count()} peluquerías, '
            f'{HaircutType.objects.count()} servicios, '
            f'{Offer.objects.count()} ofertas, '
            f'{Barber.objects.count()} profesionales, '
            f'{Reservation.objects.count()} reservas. '
            f'Nuevos: {shops_created} peluquerías, {services_created} servicios, '
            f'{offers_created} ofertas, {barbers_created} profesionales, '
            f'{reservations_created} reservas.'
        ))
        self.stdout.write('Cliente demo: cliente@barberapp.dev / 123456')
        self.stdout.write('Barbero demo: barbero@barberapp.dev / 123456')


