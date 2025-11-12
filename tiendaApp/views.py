from django.shortcuts import render, redirect, get_object_or_404
from django.forms import inlineformset_factory
from .models import Producto, Venta, DetalleVenta
from .forms import ProductoForm, VentaForm, DetalleVentaForm


# VISTA EXISTENTE DE PRODUCTOS (sin cambios)
def lista_productos(request):
    productos = Producto.objects.all()
    return render(request, 'productos/lista.html', {'productos': productos})

# VISTA EXISTENTE DE PRODUCTOS (sin cambios)
def nuevo_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm()
    return render(request, 'productos/formulario.html', {'form': form})

def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'productos/formulario.html', {'form': form})

def eliminar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    if request.method == 'POST':
        producto.delete()
        return redirect('lista_productos')
    return render(request, 'productos/confirmar_eliminar.html', {'producto': producto})

# NUEVAS VISTAS PARA VENTAS
def lista_ventas(request):
    ventas = Venta.objects.all().order_by('-fecha')
    ventas_con_detalle = []

    for venta in ventas:
        detalles = DetalleVenta.objects.filter(venta=venta)
        productos = ', '.join([f"{d.producto.nombre} x{d.cantidad}" for d in detalles])
        total = sum([d.subtotal for d in detalles])
        ventas_con_detalle.append({
            'id': venta.id,
            'fecha': venta.fecha,
            'metodo_pago': venta.metodo_pago,
            'productos': productos,
            'total': total,
        })

    return render(request, 'ventas/lista_ventas.html', {
        'ventas': ventas_con_detalle
    })
def nueva_venta(request):
    DetalleFormSet = inlineformset_factory(
        Venta, DetalleVenta, form=DetalleVentaForm,
        extra=1, can_delete=True
    )

    productos = Producto.objects.all()  # <-- lista de productos para el select

    if request.method == 'POST':
        form = VentaForm(request.POST)
        formset = DetalleFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            venta = form.save(commit=False)
            venta.total = 0
            venta.save()

            for detalle in formset.save(commit=False):
                detalle.venta = venta
                detalle.precio_unitario = detalle.producto.precio
                detalle.subtotal = detalle.precio_unitario * detalle.cantidad
                detalle.save()
                venta.total += detalle.subtotal

            venta.save()
            return redirect('lista_ventas')
    else:
        form = VentaForm()
        formset = DetalleFormSet(queryset=DetalleVenta.objects.none())  # <-- vacío al inicio

    # PASAMOS los productos al template
    return render(request, 'ventas/formulario_venta.html', {
        'form': form,
        'formset': formset,
        'productos': productos
    })