from django.db import models

# 👤 Clienti
class Client(models.Model):
    nume = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    email = models.EmailField()

    def __str__(self):
        return self.nume


class Masina(models.Model):
    marca = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    an = models.IntegerField()
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='masini')
    imagine = models.URLField(null=True,blank=True)
    pret = models.DecimalField(max_digits=10, decimal_places=2,null=True,blank=True)
    def __str__(self):
        return f"{self.marca} {self.model}"


# 🧑‍🔧 Angajati
class Angajat(models.Model):
    nume = models.CharField(max_length=100)
    functie = models.CharField(max_length=50)
    salariu = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.nume


# 🔧 Servicii
class Serviciu(models.Model):
    denumire = models.CharField(max_length=100)
    pret = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.denumire


# 📅 Programari
class Programare(models.Model):
    data_programare = models.DateField()
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    masina = models.ForeignKey(Masina, on_delete=models.CASCADE)
    angajat = models.ForeignKey(Angajat, on_delete=models.SET_NULL, null=True)

    servicii = models.ManyToManyField(Serviciu, through='ProgramareServiciu')

    def __str__(self):
        return f"Programare {self.id} - {self.data_programare}"


# 🔁 Many-to-Many (intermediar)
class ProgramareServiciu(models.Model):
    programare = models.ForeignKey(Programare, on_delete=models.CASCADE)
    serviciu = models.ForeignKey(Serviciu, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('programare', 'serviciu')


# 📄 Facturi (One-to-One)
class Factura(models.Model):
    programare = models.OneToOneField(Programare, on_delete=models.CASCADE)
    suma_totala = models.DecimalField(max_digits=10, decimal_places=2)
    data_emitere = models.DateField()

    def __str__(self):
        return f"Factura {self.id}"
    



class SavedQuery(models.Model):
    """Stores a query builder configuration so users can reload it later."""
    name         = models.CharField(max_length=200)
    table_name   = models.CharField(max_length=100)
    # JSON-encoded list of field names, e.g. '["id", "nume", "email"]'
    fields       = models.TextField(default='[]')
    filter_field = models.CharField(max_length=100, blank=True)
    filter_op    = models.CharField(max_length=20, blank=True, default='icontains')
    filter_value = models.CharField(max_length=500, blank=True)
    order_by     = models.CharField(max_length=100, blank=True)
    row_limit    = models.PositiveIntegerField(default=200)
    created_at   = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        ordering = ['-created_at']
 
    def __str__(self):
        return self.name
 

 