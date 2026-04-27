from django.contrib import admin
from .models import *

# 🔁 INLINE pentru servicii în programare (ManyToMany)
class ProgramareServiciuInline(admin.TabularInline):
    model = ProgramareServiciu
    extra = 1


# 📄 INLINE pentru factura (OneToOne)
class FacturaInline(admin.StackedInline):
    model = Factura
    extra = 0
    max_num = 1


# 👤 CLIENT
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "nume", "telefon", "email")
    search_fields = ("nume", "telefon", "email")
    list_filter = ("nume",)


# 🚗 MASINA
@admin.register(Masina)
class MasinaAdmin(admin.ModelAdmin):
    list_display = ("id", "marca", "model", "an", "client", "pret")
    search_fields = ("marca", "model", "client__nume")
    list_filter = ("marca", "an")
    autocomplete_fields = ("client",)


# 🧑‍🔧 ANGAJAT
@admin.register(Angajat)
class AngajatAdmin(admin.ModelAdmin):
    list_display = ("id", "nume", "functie", "salariu")
    search_fields = ("nume", "functie")
    list_filter = ("functie",)


# 🔧 SERVICIU
@admin.register(Serviciu)
class ServiciuAdmin(admin.ModelAdmin):
    list_display = ("id", "denumire", "pret")
    search_fields = ("denumire",)
    list_filter = ("pret",)


# 📅 PROGRAMARE
@admin.register(Programare)
class ProgramareAdmin(admin.ModelAdmin):
    list_display = ("id", "data_programare", "client", "masina", "angajat")
    search_fields = ("client__nume", "masina__marca", "masina__model")
    list_filter = ("data_programare", "angajat")

    autocomplete_fields = ("client", "masina", "angajat")

    inlines = [ProgramareServiciuInline, FacturaInline]


# 🔁 PROGRAMARE SERVICIU (optional view)
@admin.register(ProgramareServiciu)
class ProgramareServiciuAdmin(admin.ModelAdmin):
    list_display = ("programare", "serviciu")
    search_fields = ("programare__id", "serviciu__denumire")


# 📄 FACTURA
@admin.register(Factura)
class FacturaAdmin(admin.ModelAdmin):
    list_display = ("id", "programare", "suma_totala", "data_emitere")
    search_fields = ("programare__id", "programare__client__nume")
    list_filter = ("data_emitere",)