from functools import wraps

from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import render, redirect
from .models import Usuario, Tarefa, Status


# Create your views here.

def login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if "usuario_id" not in request.session:
            return redirect("login")
        return view_func(request, *args, **kwargs)
    return wrapper


def login_view(request):
    erro = None
    if request.method == 'POST':
        nome = request.POST.get("nome")
        senha = request.POST.get("senha")

        try:
            usuario = Usuario.objects.get(nome=nome)
            if usuario.senha == senha:
                request.session["usuario_id"] = usuario.id
                return redirect("tarefas")
            else:
                erro = "senha errada"
        except Usuario.DoesNotExist:
            erro = "n existe"

    return render(request, "login.html", {"erro": erro})

def logout_view(request):
    request.session.flush()
    return redirect("login")


def cadastro_view(request):
    erro = None

    if request.method == "POST":
        nome = request.POST.get("nome")
        senha = request.POST.get("senha")

        if Usuario.objects.filter(nome=nome).exists():
            erro = "Este nome já está em uso"
        else:
            usuario = Usuario(nome=nome, senha=senha)
            usuario.save()
            return redirect("login")

    return render(request, "cadastro.html", {"erro": erro})


from django.http import HttpResponse


@login_required
def tarefas_view(request):
    usuario_id = request.session["usuario_id"]
    usuario = Usuario.objects.get(id=usuario_id)

    status_filtro_id = request.GET.get("status")
    if status_filtro_id:
        minhas_tarefas = Tarefa.objects.filter(usuario_task=usuario, status_id=status_filtro_id)
        outras_tarefas = Tarefa.objects.exclude(usuario_task=usuario).filter(status_id=status_filtro_id)
    else:
        minhas_tarefas = Tarefa.objects.filter(usuario_task=usuario)
        outras_tarefas = Tarefa.objects.exclude(usuario_task=usuario)

    todos_usuarios = Usuario.objects.all()
    todos_status = Status.objects.all()

    if request.method == "POST":
        if "nova_tarefa" in request.POST:
            titulo = request.POST.get("titulo")
            descricao = request.POST.get("descricao")
            status_id = request.POST.get("status_id")
            status = Status.objects.get(id=status_id) if status_id else None
            Tarefa.objects.create(
                titulo=titulo,
                descricao=descricao,
                status=status,
                usuario_task=usuario
            )
        elif "excluir_tarefa" in request.POST:
            tarefa_id = request.POST.get("tarefa_id")
            Tarefa.objects.filter(id=tarefa_id).delete()
        else:
            tarefa_id = request.POST.get("tarefa_id")
            novo_status_id = request.POST.get("status_id")
            novo_usuario_id = request.POST.get("usuario_id")

            tarefa = Tarefa.objects.get(id=tarefa_id)
            if novo_status_id:
                tarefa.status = Status.objects.get(id=novo_status_id)
            if novo_usuario_id:
                tarefa.usuario_task = Usuario.objects.get(id=novo_usuario_id)
            tarefa.save()

        return redirect("tarefas")

    return render(request, "tarefas.html", {
        "usuario": usuario,
        "minhas_tarefas": minhas_tarefas,
        "outras_tarefas": outras_tarefas,
        "usuarios": todos_usuarios,
        "status_list": todos_status,
        "status_filtro_id": int(status_filtro_id) if status_filtro_id else None,
    })



