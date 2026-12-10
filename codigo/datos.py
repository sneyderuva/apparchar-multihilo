from taquilla import Evento, Localidad

APERTURA_FLASH = 60  # segundos que faltan para abrir la venta flash del stand-up


def crear_eventos():
    return [
        Evento("standup-llanero", "Stand-up: Llanero pero no tanto", "Teatro", "Teatrino El Morichal", "Aguazul",
               "Viernes 18 de diciembre · 7:00 p. m.",
               "Una hora de humor sobre la vida en el llano. Función única con 60 sillas: la venta abre a una hora fija.",
               [Localidad("Única", 30000, 60)], abre_en=APERTURA_FLASH),
        Evento("rock-llanero", "Noche de rock llanero: Sabana Eléctrica en vivo", "Concierto", "Bar La Tranquera",
               "Yopal", "Sábado 12 de diciembre · 9:00 p. m.",
               "Sabana Eléctrica presenta su nuevo disco con invitados de la escena llanera. Mayores de 18 años.",
               [Localidad("Preventa", 25000, 50), Localidad("General", 35000, 100)]),
        Evento("arpa-monterrey", "Encuentro de arpa, cuatro y maracas de Monterrey", "Festival",
               "Parque principal de Monterrey", "Monterrey", "Domingo 13 de diciembre · 3:00 p. m.",
               "Encuentro gratuito de músicos llaneros. La boleta solo controla el aforo del parque.",
               [Localidad("Entrada libre", 0, 400)]),
        Evento("festival-tauramena", "Festival de música llanera de Tauramena", "Festival",
               "Coliseo cubierto de Tauramena", "Tauramena", "19 y 20 de diciembre · 4:00 p. m.",
               "Dos días de arpa, cuatro y maracas con agrupaciones de todo el Casanare.",
               [Localidad("General", 40000, 2000), Localidad("VIP", 120000, 300)]),
        Evento("microfutbol-yopal", "Torneo relámpago de microfútbol", "Deportes", "Polideportivo La Campiña",
               "Yopal", "Domingo 27 de diciembre · 8:00 a. m.",
               "Doce equipos, un solo día y la final a las 5:00 p. m.",
               [Localidad("General", 10000, 300)]),
    ]
