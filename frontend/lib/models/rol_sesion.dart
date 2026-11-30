enum RolSesion {
  admin,
  operador,
  lector,
  demo;

  bool get administraCatalogo => this == admin || this == demo;

  bool get registraMovimientos => administraCatalogo || this == operador;
}
