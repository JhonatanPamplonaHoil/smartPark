Imports System.IO.Ports
Imports System.IO
Imports System.Drawing

Public Class Form1

    ' Declaramos la variable miembro de la clase para el ESP32-CAM
    Dim WithEvents SerialPort1 As New SerialPort()

    ' Buffer dinámico para ir juntando los bytes que forman cada foto
    Private rawBuffer As New List(Of Byte)()

    ' Rectángulos calibrados para formato QVGA (320x240)
    ' Parámetros: (X, Y, Ancho, Alto)
    Private Espacio1 As New Rectangle(25, 40, 110, 160)
    Private Espacio2 As New Rectangle(165, 40, 110, 155)

    ' Variables para almacenar el estado de ocupación (True = Ocupado)
    Private Espacio1Ocupado As Boolean = False
    Private Espacio2Ocupado As Boolean = False

    ' Imagen patrón de referencia con el estacionamiento vacío
    Private ImagenBase As Bitmap = Nothing

    Private Sub Form1_Load(sender As Object, e As EventArgs) Handles MyBase.Load
        cargarPuertos()

        ' Estado inicial del cuadro de la cámara al abrir el programa
        EstaCam1.Text = "Desconectado"
        EstaCam1.BackColor = Color.LightGray
    End Sub

    Private Sub cargarPuertos()
        Try
            ' CARGAMOS LOS PUERTOS DISPONIBLES EN EL COMBOBOX CbPuerto
            CbPuerto.Items.Clear()
            Dim ports As String() = SerialPort.GetPortNames()
            CbPuerto.Items.AddRange(ports)
        Catch ex As Exception
            MessageBox.Show("Error al cargar los puertos: " & ex.Message)
        End Try
    End Sub

    Private Sub BtnConectar1_Click(sender As Object, e As EventArgs) Handles BtnConectar1.Click
        Try
            ' Validar que el usuario haya seleccionado un puerto en el ComboBox
            If CbPuerto.SelectedItem IsNot Nothing Then

                ' Si el puerto ya está abierto por algún motivo, lo cerramos antes de reconfigurar
                If SerialPort1.IsOpen Then
                    SerialPort1.Close()
                End If

                ' Asignamos el nombre del puerto seleccionado y la velocidad del ESP32-CAM
                SerialPort1.PortName = CbPuerto.SelectedItem.ToString()
                SerialPort1.BaudRate = 115200

                ' Configuraciones adicionales para la recepción estable de ráfagas de bytes (imágenes)
                SerialPort1.ReadBufferSize = 65536 ' Ampliamos el buffer para que no se sature con el JPG

                ' Limpiamos buffers e imágenes anteriores para una nueva conexión limpia
                rawBuffer.Clear()
                ImagenBase = Nothing

                ' Abrimos el puerto
                SerialPort1.Open()

                ' Actualizamos el cuadro de estado a Conectado (Fondo Verde)
                EstaCam1.Text = "Conectado"
                EstaCam1.BackColor = Color.LightGreen

                ' Registramos la acción en la lista inferior
                RegistrarAccion("Conectado exitosamente al puerto: " & SerialPort1.PortName)
                RegistrarAccion("Por favor, espera a que aclare la cámara y da doble clic en el video para calibrar.")
            Else
                MessageBox.Show("Por favor, selecciona un puerto COM válido de la lista antes de conectar.")
            End If

        Catch ex As Exception
            ' Si falla la conexión, actualizamos el cuadro de estado a Error (Fondo Rojo/Rosa)
            EstaCam1.Text = "Error"
            EstaCam1.BackColor = Color.MistyRose

            ' Captura errores comunes (ej. si el puerto está ocupado por el Monitor Serie de Arduino)
            MessageBox.Show("Error al intentar conectar con el ESP32-CAM: " & ex.Message)
        End Try
    End Sub

    Private Sub BtnDesconectar1_Click(sender As Object, e As EventArgs) Handles BtnDesconectar1.Click
        Try
            ' Validar que el objeto SerialPort exista y esté actualmente abierto
            If SerialPort1 IsNot Nothing AndAlso SerialPort1.IsOpen Then

                ' Cerramos el puerto de forma segura
                SerialPort1.Close()

                ' Actualizamos el cuadro de estado a Desconectado (Fondo Gris)
                EstaCam1.Text = "Desconectado"
                EstaCam1.BackColor = Color.LightGray

                ' Limpiamos el PictureBox y la referencia de imagen
                ViCam1.Image = Nothing
                ImagenBase = Nothing

                ' Registramos la desconexión en la lista inferior
                RegistrarAccion("Puerto cerrado. Desconectado de la cámara con éxito.")
            Else
                ' Si intentan desconectar cuando ya estaba cerrado, avisamos en la consola
                RegistrarAccion("El puerto ya se encuentra cerrado.")
            End If

        Catch ex As Exception
            ' Captura cualquier error inesperado al intentar liberar el recurso del puerto
            MessageBox.Show("Error al intentar desconectar el ESP32-CAM: " & ex.Message)
        End Try
    End Sub

    Private Sub ViCam1_DoubleClick(sender As Object, e As EventArgs) Handles ViCam1.DoubleClick
        ImagenBase = Nothing
        RegistrarAccion("Recalibrando... Se capturará una nueva imagen base en el siguiente cuadro.")
    End Sub


    Private Sub SerialPort1_DataReceived(sender As Object, e As SerialDataReceivedEventArgs) Handles SerialPort1.DataReceived
        Try
            If Not SerialPort1.IsOpen Then Exit Sub

            ' Leer los bytes acumulados en este instante y pasarlos a nuestra lista
            Dim bytesPorLeer As Integer = SerialPort1.BytesToRead
            Dim tempBuffer(bytesPorLeer - 1) As Byte
            SerialPort1.Read(tempBuffer, 0, bytesPorLeer)
            rawBuffer.AddRange(tempBuffer)

            ' Procesar el buffer buscando las etiquetas del Arduino
            ProcesarFlujoDeVideo()
        Catch ex As Exception
            ' Evitar colapsos por sincronización de hilos paralelos
        End Try
    End Sub

    Private Sub ProcesarFlujoDeVideo()
        ' Convertimos el buffer a un string temporal para buscar los delimitadores de texto
        Dim tempString As String = System.Text.Encoding.ASCII.GetString(rawBuffer.ToArray())

        Dim inicioStr As String = "---INICIO_FOTO---" & vbCrLf
        Dim finStr As String = vbCrLf & "---FIN_FOTO---" & vbCrLf

        Dim idxInicio As Integer = tempString.IndexOf(inicioStr)
        Dim idxFin As Integer = tempString.IndexOf(finStr)

        ' Si tenemos una foto completa delimitada en el buffer
        If idxInicio <> -1 AndAlso idxFin <> -1 AndAlso idxFin > idxInicio Then

            ' Calcular posiciones reales de los bytes de la imagen
            Dim byteInicio As Integer = idxInicio + inicioStr.Length
            Dim longitudImagen As Integer = idxFin - byteInicio

            If longitudImagen > 0 Then
                Try
                    ' Extraer el sub-arreglo que contiene el JPEG puro
                    Dim jpegBytes(longitudImagen - 1) As Byte
                    rawBuffer.CopyTo(byteInicio, jpegBytes, 0, longitudImagen)

                    ' Convertir los bytes binarios directos en un objeto de imagen (Bitmap)
                    Using ms As New MemoryStream(jpegBytes)
                        Dim frameOriginal As New Bitmap(ms)

                        ' Procesar el análisis de pixeles y pintar los recuadros
                        AnalizarYDibujarEstacionamiento(frameOriginal)
                    End Using
                Catch
                    ' Cuadro corrupto omitido (común en ráfagas seriales continuas)
                End Try
            End If

            ' Limpiar del buffer la sección de datos que ya procesamos
            rawBuffer.RemoveRange(0, idxFin + finStr.Length)
        ElseIf rawBuffer.Count > 100000 Then
            ' Limpieza de seguridad si se acumula basura por desconexión repentina
            rawBuffer.Clear()
        End If
    End Sub

    Private Sub AnalizarYDibujarEstacionamiento(frame As Bitmap)
        ' Si es la primera imagen que llega (o si borramos la anterior con doble clic),
        ' la guardamos como patrón de referencia del estacionamiento totalmente vacío.
        If ImagenBase Is Nothing Then
            ImagenBase = CType(frame.Clone(), Bitmap)
            RegistrarAccion("Imagen base capturada con éxito. Calibración lista.")
            Exit Sub
        End If

        ' Ejecutar el cálculo matemático de variación de pixeles para cada espacio
        Espacio1Ocupado = ValidarEspacioOcupado(frame, ImagenBase, Espacio1)
        Espacio2Ocupado = ValidarEspacioOcupado(frame, ImagenBase, Espacio2)

        ' Crear un lienzo gráfico sobre la imagen para pintarle encima los rectángulos
        Using g As Graphics = Graphics.FromImage(frame)

            ' Configuración de fuentes para los letreros flotantes
            Dim fuente As New Font("Arial", 10, FontStyle.Bold)

            ' --- DIBUJAR ESPACIO 1 ---
            Dim colorEspacio1 As Color = If(Espacio1Ocupado, Color.Red, Color.Green)
            Dim textoEspacio1 As String = If(Espacio1Ocupado, "OCUPADO", "LIBRE")
            g.DrawRectangle(New Pen(colorEspacio1, 3), Espacio1)
            g.DrawString("Espacio 1: " & textoEspacio1, fuente, New SolidBrush(colorEspacio1), Espacio1.X, Espacio1.Y - 18)

            ' --- DIBUJAR ESPACIO 2 ---
            Dim colorEspacio2 As Color = If(Espacio2Ocupado, Color.Red, Color.Green)
            Dim textoEspacio2 As String = If(Espacio2Ocupado, "OCUPADO", "LIBRE")
            g.DrawRectangle(New Pen(colorEspacio2, 3), Espacio2)
            g.DrawString("Espacio 2: " & textoEspacio2, fuente, New SolidBrush(colorEspacio2), Espacio2.X, Espacio2.Y - 18)

        End Using

        ' Clonar el cuadro editado al hilo principal de la interfaz para mostrarlo en ViCam1
        ViCam1.Invoke(Sub()
                          If ViCam1.Image IsNot Nothing Then ViCam1.Image.Dispose()
                          ViCam1.Image = CType(frame.Clone(), Image)
                      End Sub)
    End Sub

    Private Function ValidarEspacioOcupado(frameActual As Bitmap, base As Bitmap, area As Rectangle) As Boolean
        Dim sumaDiferencias As Long = 0
        Dim totalPixeles As Integer = 0

        ' Analizar la cuadrícula interna recortada del recuadro (repasando cada 3 pixeles por velocidad)
        For x As Integer = area.X To area.X + area.Width - 1 Step 3
            For y As Integer = area.Y To area.Y + area.Height - 1 Step 3
                ' Asegurar que no nos salgamos de los límites físicos reales de la imagen
                If x < frameActual.Width AndAlso y < frameActual.Height AndAlso x < base.Width AndAlso y < base.Height Then
                    Dim cActual As Color = frameActual.GetPixel(x, y)
                    Dim cBase As Color = base.GetPixel(x, y)

                    ' Calcular la diferencia absoluta en escala de grises simplificada
                    Dim brilloActual As Integer = (CInt(cActual.R) + cActual.G + cActual.B) \ 3
                    Dim brilloBase As Integer = (CInt(cBase.R) + cBase.G + cBase.B) \ 3

                    sumaDiferencias += Math.Abs(brilloActual - brilloBase)
                    totalPixeles += 1
                End If
            Next
        Next

        If totalPixeles = 0 Then Return False

        ' Promedio final de cambio de color en esa zona
        Dim promedioCambio As Double = sumaDiferencias / totalPixeles

        ' UMBRAL AJUSTADO: 38 (Menos sensible a ruidos, ideal para detectar juguetes o cambios claros)
        Return (promedioCambio > 60)
    End Function

    Private Sub RegistrarAccion(mensaje As String)
        Try
            ' Validar si se requiere invocar (por si los datos llegan desde el hilo del puerto serial)
            If ListAction.InvokeRequired Then
                ListAction.Invoke(Sub() RegistrarAccion(mensaje))
            Else
                ' Formateamos el mensaje con la hora actual y lo añadimos al ListBox
                Dim lineaLog As String = "[" & DateTime.Now.ToString("HH:mm:ss") & "] " & mensaje
                ListAction.Items.Add(lineaLog)

                ' Hace un scroll automático hacia abajo para mostrar siempre el último mensaje
                ListAction.TopIndex = ListAction.Items.Count - 1
            End If
        Catch ex As Exception
            ' Evita que la app se caiga si falla el log de forma interna
        End Try
    End Sub

End Class