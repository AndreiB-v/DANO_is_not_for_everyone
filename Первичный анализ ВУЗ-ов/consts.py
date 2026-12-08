# ========================== КАТЕГОРИАЛЬНЫЕ ПРИЗНАКИ ==========================

CAT_COLUMNS = ['VUZ_name', 'region', 'fedDistrict', 'type', 'profile']

# ========================== БИНАРНЫЕ ПРИЗНАКИ ==========================

TOP5_100 = ['top5_100', 'top5_100_1stage', 'top5_100_2stage']
PRIORITY2030 = ['priority2030', 'priority2030_stage1', 'priority2030_stage2', 'priority2030_withFilials']
# ведущий вуз — участник Проекта 5—100, МГУ или СПбГУ (23 вуза)
LEADING = ['leading', 'leading_withFilials']

STATUSES = ['FU', 'NIU', 'opornyVuz']
PROFILES = ['profileHard', 'profileMed', 'profileAgro', 'profileEcon', 'profileLaw', 'profilePedagogy', 'profileHum',
            'profileArtSport', 'profileOther']
BINARY_COLUMNS = TOP5_100 + PRIORITY2030 + LEADING + STATUSES + PROFILES + [
    # филиал
    'filial',
    # вуз есть в данных во все годы периода 2018—2024
    'balanced',
    # вуз находится в ДНР, ЛНР, Запорожской или Херсонской области
    'newRegions',
    # вуз находится в Москве, Санкт-Петербурге, Московской или Ленинградской области
    'regionDummy',
    'aspirantura'
]

# ========================== ЧИСЛОВЫЕ ПРИЗНАКИ ==========================

# НИОКР или R&D (научно-исследовательские и опытно-конструкторские работы)
RnD = ['RnDVolume', 'RnDIncomesInTotalIncomes', 'RnDIncomesPerFaculty', 'RnDIncomesOutBudgetPerFaculty']

# число статей в РИНЦ, Web of Science и Scopus на 100 педагогов
PAPERS = ['RINZPapersPer100Faculty', 'WoSPapersPer100Faculty', 'ScopusPapersPer100Faculty']
# количество публикаций на 100 работников/с зарубежными авторами
PUBLICATIONS = ['totalPublicationsPer100Faculty', 'papersWithForeignAuthors']

# число цитирование в РИНЦ, Web of Science и Scopus на 100 педагогов
CITES = ['RINZCitesPer100Faculty', 'WoSCitesPer100Faculty', 'ScopusCitesPer100Faculty']

# доходы вуза
# uniIncomeOutBudgetShare - доля внебюджетного дохода
# uniIncomeGovBudgetShare - доля доходов от государства
# uniIncomeRegBudgetShare - доля доходов от региона
UNI_INCOME_ALL = ['uniIncomeAll', 'uniIncomePerFaculty', 'uniAllIncomesPerStudent']
UNI_INCOME_BY_CATEGORY = ['uniIncomeOutBudgetShare', 'uniIncomeGovBudgetShare', 'uniIncomeRegBudgetShare',
                          'RnDIncomesPerFaculty']

# ЕГЭ и олимпиады
SCORE = ['averageScore', 'averageScoreBudget', 'averageScorePay', 'minAverageScore']
# olympiadStudentsEnrolledNumber - число победителей и призеров олимпиад на первом курсе
# olympiadStudentsPercent - доля победителей и призеров олимпиад среди принятых в бакалавриат и специалитет
OLYMPIAD = ['olympiadStudentsEnrolledNumber', 'olympiadStudentsPercent']

# зарубежные студенты и преподаватели
FOREIGN_STUDENTS = ['SNGStudentsShare', 'foreignFarStudentsShare']
FOREIGN_FACULTY = ['foreignFacultyShare']

# студенты
# studentsPerFaculty - число студентов на одного преподавателя
# profileShare - доля студентов, обучающихся в преобладающей группе специальностей
STUDENTS_COUNT = ['students', 'studentsPerFaculty', 'profileShare']
STUDENTS_OFFLINE = ['offlineStudents', 'offlineShare']
STUDENT_BY_STAGES = ['studentsBAShare', 'studentsMAShare', 'aspStudents', 'aspStudentsPer100Students']

# преподаватели
FACULTY_WAGE = ['averageWageFacultyTeaching', 'facultyWageToRegionalAverage']  # зарплата
FACULTY_AGE = ['facultyYoungShare', 'faculty40_64Share', 'faculty65plusShare',
               'cleverFacultyShare', 'facultyUnder65Share']  # возраст
# workers - количество работников
# facultyTeaching - количество преподавателей
# facultyResearch - количество научных работников
# permanentFacultyShare - доля штатных работников среди преподавателей
FACULTY_COUNT = ['workers', 'facultyTeaching', 'facultyResearch', 'permanentFacultyShare']
# PhDFacultyTeachingShare - доля с ученой степенью
# facultyCandidatesShare - доля кандидатов наук
# facultyDoctorsShare - доля докторов наук
# defendedFacultyShare - доля защитивших диссерртацию
# grantsPer100Faculty - число полученных грантов на 100 научно-педагогических работников
FACULTY_SCIENTISTS = ['PhDFacultyTeachingShare', 'facultyCandidatesShare', 'facultyDoctorsShare',
                      'defendedFacultyShare', 'grantsPer100Faculty']

NUMERIC_COLUMNS = (RnD + PUBLICATIONS + PAPERS + CITES +
                   UNI_INCOME_ALL + UNI_INCOME_BY_CATEGORY + SCORE + OLYMPIAD + FOREIGN_STUDENTS +
                   FOREIGN_FACULTY + STUDENTS_COUNT + STUDENTS_OFFLINE +
                   STUDENT_BY_STAGES + FACULTY_WAGE + FACULTY_AGE +
                   FACULTY_COUNT + FACULTY_SCIENTISTS + ['ID', 'year', 'headID'])
