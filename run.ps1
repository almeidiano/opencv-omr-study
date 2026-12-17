$ErrorActionPreference = "Stop"

# Requer um servidor X rodando no Windows (ex: VcXsrv / XLaunch)
# com "Disable access control" marcado.
$env:DISPLAY = "host.docker.internal:0.0"

docker run --rm `
    -e DISPLAY=$env:DISPLAY `
    -e QT_X11_NO_MITSHM=1 `
    opencv-interpolation
