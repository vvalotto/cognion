@US-13.2.4
Feature: El portal del estudiante con varias comisiones (US-13.2.4)
  Como estudiante
  Quiero ver mi desempeño de cada comisión, también de las que ya terminé
  Para tener todo en un solo lugar

  # Las pantallas (Mis actividades agrupadas, el selector, los avisos y las redirecciones)
  # se prueban con Vitest. Estos escenarios cubren lo que cambia en la API.

  # --- A. Datos para pedir el desempeño de una cursada anterior ---

  @backend @happy-path
  Scenario: Una cursada anterior dice de qué materia es
    Given un estudiante que dejó una comisión de una materia
    When consulta sus comisiones
    Then la cursada anterior trae el identificador de esa materia

  @backend
  Scenario: Una cursada anterior por cierre también
    Given un estudiante anotado en una comisión que después se cerró
    When consulta sus comisiones
    Then la cursada anterior trae el identificador de su materia

  # --- B. Desempeño de una comisión que ya no cursa ---

  @backend @happy-path
  Scenario: Las evaluaciones de una cursada anterior vienen con el nombre de la actividad
    Given un estudiante que rindió la actividad "Parcial 1" en una comisión que después dejó
    When pide su desempeño de la materia, de esa comisión
    Then ve esa evaluación con el título "Parcial 1" y la fecha de apertura de la actividad

  @backend
  Scenario: Una actividad sin título trae la fecha para nombrarla
    Given un estudiante que rindió una actividad sin título en una comisión que después dejó
    When pide su desempeño de la materia, de esa comisión
    Then el título viene vacío y la fecha de apertura viene informada

  @backend
  Scenario: Las evaluaciones de la comisión que cursa también traen el nombre
    Given un estudiante que rindió la actividad "Parcial 1" en la comisión que cursa
    When pide su desempeño de la materia, de esa comisión
    Then ve esa evaluación con el título "Parcial 1"

  @backend
  Scenario: Una cursada anterior sin nada rendido
    Given un estudiante que dejó una comisión sin haber rendido nada
    When pide su desempeño de la materia, de esa comisión
    Then recibe el resumen en cero y sin evaluaciones

  # --- C. Recursar: cada comisión por separado ---

  @backend
  Scenario: Recursar no mezcla los resultados
    Given un estudiante que rindió "Parcial 1" en una comisión cerrada de una materia
    And que ahora cursa otra comisión de esa materia, donde rindió "Parcial 2"
    When pide su desempeño de la materia, de cada comisión
    Then de la cerrada ve solo "Parcial 1"
    And de la que cursa ve solo "Parcial 2"

  # --- Permisos ---

  @backend
  Scenario: Solo ve las comisiones en las que estuvo
    Given un estudiante y una comisión en la que nunca estuvo inscripto
    When pide su desempeño de la materia, de esa comisión
    Then recibe 403

  @backend
  Scenario Outline: Solo un estudiante ve su desempeño
    Given <quién>
    When intenta pedir un desempeño por comisión
    Then recibe <respuesta>

    Examples:
      | quién              | respuesta |
      | un docente         | 403       |
      | un administrador   | 403       |
      | alguien sin sesión | 401       |
