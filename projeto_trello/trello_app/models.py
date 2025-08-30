from django.db import models


# Create your models here.
class Usuario(models.Model):
    nome = models.CharField(max_length=30)
    senha = models.CharField(max_length=50)

    def __str__(self):
        return self.nome

class Status(models.Model):
    descricao = models.CharField(max_length=15)

    def __str__(self):
        return self.descricao
class Tarefa(models.Model):
    titulo = models.CharField(max_length=30)
    descricao = models.CharField(max_length=100)
    status = models.ForeignKey(Status, on_delete=models.CASCADE)
    usuario_task = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.titulo
