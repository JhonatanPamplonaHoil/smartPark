Imports System.IO.Ports
Imports System.IO

Public Class Form1

    ' Declaramos la variable miembro de la clase para el ESP32-CAM
    Dim WithEvents SerialPort1 As New SerialPort()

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

                ' Abrimos el puerto
                SerialPort1.Open()

                ' Actualizamos el cuadro de estado a Conectado (Fondo Verde)
                EstaCam1.Text = "Conectado"
                EstaCam1.BackColor = Color.LightGreen

                ' Registramos la acción en la lista inferior
                RegistrarAccion("Conectado exitosamente al puerto: " & SerialPort1.PortName)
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

                ' Registramos la desconexión en la lista inferior
                RegistrarAccion("Se ha desconenctado la camará con exito.")
            Else
                ' Si intentan desconectar cuando ya estaba cerrado, avisamos en la consola
                RegistrarAccion("El puerto ya se encuentra cerrado.")
            End If

        Catch ex As Exception
            ' Captura cualquier error inesperado al intentar liberar el recurso del puerto
            MessageBox.Show("Error al intentar desconectar el ESP32-CAM: " & ex.Message)
        End Try
    End Sub

    ''' <summary>
    ''' Método para agregar logs de manera ordenada al ListBox ListAction de forma segura
    ''' </summary>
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