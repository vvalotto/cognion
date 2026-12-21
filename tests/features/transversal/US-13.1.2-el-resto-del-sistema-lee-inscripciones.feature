@US-13.1.2
Feature: Rendir, informes y cierre con varias inscripciones (US-13.1.2)
  Como estudiante
  Quiero que rendir, los informes y los avisos funcionen con todas mis inscripciones
  Para cursar dos materias, o recursar, sin que una cursada interfiera con la otra

  # --- A. Rendir ---

  @backend @happy-path
  Scenario: Rendir en dos materias
    Given un estudiante inscripto en una comisión abierta de Ingeniería de Software y en otra de Gestión de Proyectos
    And una actividad abierta dirigida a cada una de esas comisiones
    When lista sus actividades
    Then ve la actividad de cada materia y puede iniciar las dos

  @backend
  Scenario: Una comisión cerrada no bloquea a las otras
    Given un estudiante inscripto en la comisión A, cerrada, y en la comisión G, abierta, de otra materia
    When inicia una actividad dirigida a G
    Then puede rendirla

  @backend
  Scenario: No se rinde en una cursada anterior
    Given un estudiante que recursa: inscripto en A, cerrada, y en B, abierta, de la misma materia
    When lista las actividades de la materia e intenta iniciar una dirigida solo a A
    Then la ve marcada como de comisión cerrada
    And el inicio se rechaza porque la comisión está cerrada

  @backend
  Scenario: Dejar la materia quita sus actividades
    Given un estudiante que dejó la comisión A
    When intenta iniciar una actividad dirigida solo a A que no había empezado
    Then no la ve en su listado
    And el inicio se rechaza porque no pertenece a la actividad

  @backend
  Scenario: Terminar lo que se había empezado antes de dejar la materia
    Given un estudiante con una evaluación en curso en una actividad de A
    When deja la materia
    Then puede retomar esa evaluación y finalizarla

  @backend
  Scenario: Cambiar de comisión no da otro intento
    Given una actividad dirigida a A y a B, ya finalizada por un estudiante de A
    When el estudiante se cambia a B y lista sus actividades
    Then la ve como rendida, con su evaluación anterior
    And no se le crea una evaluación nueva

  # --- B. Sesiones en vivo ---

  @backend
  Scenario: Unirse a una sesión en vivo de la segunda materia
    Given un estudiante inscripto en A y en G, ambas abiertas
    When se une a una sesión en vivo de G
    Then queda unido
    And en su listado ve las sesiones de A y las de G

  @backend
  Scenario: No se entra a la sesión en vivo de una comisión ajena
    Given un estudiante inscripto solo en A
    When intenta unirse o acceder a una sesión en vivo de G
    Then se rechaza porque no pertenece a esa comisión

  @backend
  Scenario: No se une a la sesión en vivo de una comisión cerrada
    Given un estudiante inscripto en A, cerrada, y en G, abierta
    When intenta unirse a una sesión en vivo de A
    Then se rechaza porque la comisión está cerrada

  # --- C. Lo que ve el docente ---

  @backend
  Scenario: El informe de la comisión nueva no arrastra la cursada anterior
    Given un estudiante que rindió en A, cerrada, y recursa en B de la misma materia
    When el docente de B pide desempeño, evolución, tasa de error y preguntas más falladas de B
    Then ninguno de los cuatro informes cuenta lo rendido en A

  @backend
  Scenario: Un docente no ve lo que el estudiante hizo con otro docente de la materia
    Given un estudiante que rindió y jugó en vivo en A con un docente, y recursa en B con otro
    When el docente de B consulta el desempeño y la evolución del estudiante en la materia
    Then ve solo las evaluaciones de actividades de B y las sesiones en vivo de B

  @backend
  Scenario: El informe por materia sin filtrar comisión se acota a las comisiones del docente
    Given evaluaciones rendidas en actividades de A y de B, de la misma materia
    When un docente asignado solo a B pide la tasa de error de la materia sin elegir comisión
    Then solo cuentan las evaluaciones de actividades de B

  @backend
  Scenario: Un docente no abre la revisión de una evaluación de otra comisión
    Given una evaluación de una actividad dirigida solo a A
    When la pide un docente asignado solo a B, comisión en la que el estudiante recursa
    Then se rechaza por falta de autorización

  @backend
  Scenario: El docente sigue abriendo la revisión de quien dejó su comisión
    Given un estudiante que rindió una actividad de A y después dejó la materia
    When el docente de A pide la revisión de esa evaluación
    Then la obtiene

  @backend
  Scenario: La completitud se acota a las comisiones del docente
    Given una actividad dirigida a A y a B, con estudiantes en ambas
    When la consulta un docente asignado solo a B
    Then ve solo a los estudiantes de B

  # --- D. Mi desempeño ---

  @backend
  Scenario: Mi desempeño de una cursada
    Given un estudiante que rindió en A, cerrada, y en B, abierta, de la misma materia
    When pide su desempeño indicando la comisión A
    Then ve solo lo rendido en A

  @backend
  Scenario: Mi desempeño sin indicar comisión
    Given un estudiante que rindió en A, cerrada, y en B, abierta, de la misma materia
    When pide su desempeño en la materia sin indicar comisión
    Then ve lo rendido en las dos, igual que hoy

  @backend
  Scenario: Mi desempeño de una comisión en la que nunca estuvo
    Given un estudiante sin inscripción, ni activa ni de baja, en la comisión C
    When pide su desempeño indicando la comisión C
    Then se rechaza por falta de autorización

  # --- E. Cierre, constancia, avisos y «Mis materias» ---

  @backend
  Scenario: El resultado final no incluye a quien dejó la materia
    Given una comisión con dos estudiantes, uno de los cuales la dejó después de rendir
    When se cierra la comisión
    Then el resultado final tiene una sola fila, la del que la siguió cursando

  @backend
  Scenario: La nota de quien se cambió de comisión
    Given un estudiante que rindió en A una actividad compartida con B y otra solo de A, y se cambió a B
    When se cierra la comisión B
    Then en su nota cuenta la actividad compartida y no la que era solo de A

  @backend
  Scenario: La constancia imprime la comisión de la actividad rendida
    Given un estudiante inscripto en A de Ingeniería de Software y en G de Gestión de Proyectos
    When pide la constancia de una evaluación de una actividad de G
    Then la constancia muestra el horario de G

  @backend
  Scenario: Aviso a quien cursa dos materias
    Given un estudiante inscripto en A y en G
    When se abre una actividad dirigida solo a G
    Then figura una vez entre los destinatarios, por G

  @backend
  Scenario: Mis materias muestra todas las que cursa
    Given un estudiante inscripto en A de Ingeniería de Software y en G de Gestión de Proyectos
    When consulta sus materias
    Then ve las dos

  # --- F. Nada cambia para quien cursa una sola ---

  @backend @regresion
  Scenario: Con una sola comisión todo funciona como antes
    Given un estudiante con una única inscripción activa, en una comisión abierta
    When rinde una actividad de su comisión y consulta su desempeño
    Then obtiene las mismas actividades, la misma evaluación y el mismo desempeño que antes del incremento
