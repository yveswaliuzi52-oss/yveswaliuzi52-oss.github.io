"""Interactive command-line interface for the School Management System."""

from datetime import date
import sqlite3
from school_manager import SchoolManager


def prompt_optional(label: str) -> str | None:
    value = input(label).strip()
    return value or None


def prompt_optional_int(label: str) -> int | None:
    value = input(label).strip()
    return int(value) if value else None


def show_dashboard(manager: SchoolManager) -> None:
    summary = manager.get_dashboard_summary()
    avg = f"{summary['average_grade']}/20" if summary["average_grade"] is not None else "N/A"
    att = summary["attendance"]
    print("\n=== TABLEAU DE BORD ===")
    print(f"Élèves      : {summary['students']}")
    print(f"Enseignants : {summary['teachers']}")
    print(f"Classes     : {summary['classes']}")
    print(f"Moyenne     : {avg}")
    print(
        f"Présences   : {att['present']} présent(s) | "
        f"{att['absent']} absent(s) | {att['late']} retard(s)"
    )


def main() -> None:
    manager = SchoolManager()

    menu = """
=================================
  SCHOOL MANAGEMENT SYSTEM (PY)
=================================
1. Tableau de bord
2. Ajouter un enseignant
3. Lister les enseignants
4. Ajouter une classe
5. Lister les classes
6. Ajouter un élève
7. Lister / rechercher des élèves
8. Supprimer un élève
9. Enregistrer une note
10. Voir les notes d'un élève
11. Marquer la présence
12. Voir les présences d'un élève
0. Quitter
"""

    while True:
        print(menu)
        choice = input("Choisissez une option : ").strip()
        try:
            if choice == "1":
                show_dashboard(manager)
            elif choice == "2":
                name = input("Nom complet : ")
                subject = input("Matière : ")
                email = prompt_optional("Email (optionnel) : ")
                tid = manager.add_teacher(name, subject, email)
                print(f"Enseignant ajouté (ID={tid}).")
            elif choice == "3":
                for t in manager.list_teachers():
                    print(f"[{t['id']}] {t['full_name']} — {t['subject']} ({t['email'] or '—'})")
            elif choice == "4":
                name = input("Nom de la classe : ")
                level = input("Niveau : ")
                teacher_id = prompt_optional_int("ID de l'enseignant principal (optionnel) : ")
                cid = manager.add_class(name, level, teacher_id)
                print(f"Classe ajoutée (ID={cid}).")
            elif choice == "5":
                for c in manager.list_classes():
                    print(
                        f"[{c['id']}] {c['name']} ({c['level']}) — "
                        f"Prof: {c['teacher_name'] or '—'} | Élèves: {c['student_count']}"
                    )
            elif choice == "6":
                name = input("Nom complet de l'élève : ")
                email = prompt_optional("Email (optionnel) : ")
                class_id = prompt_optional_int("ID de la classe (optionnel) : ")
                sid = manager.add_student(name, email, class_id)
                print(f"Élève ajouté (ID={sid}).")
            elif choice == "7":
                search = input("Recherche (Entrée pour tout afficher) : ")
                for s in manager.list_students(search):
                    print(
                        f"[{s['id']}] {s['full_name']} — "
                        f"Classe: {s['class_name'] or '—'} ({s['email'] or '—'})"
                    )
            elif choice == "8":
                sid = int(input("ID de l'élève à supprimer : "))
                print("Élève supprimé." if manager.delete_student(sid) else "Élève introuvable.")
            elif choice == "9":
                sid = int(input("ID de l'élève : "))
                subject = input("Matière : ")
                score = float(input("Note (0 à 20) : "))
                gid = manager.record_grade(sid, subject, score)
                print(f"Note enregistrée (ID={gid}).")
            elif choice == "10":
                sid = int(input("ID de l'élève : "))
                grades = manager.get_student_grades(sid)
                if not grades:
                    print("Aucune note enregistrée.")
                for g in grades:
                    print(f"- {g['subject']} : {g['score']}/20 ({g['recorded_at']})")
            elif choice == "11":
                sid = int(input("ID de l'élève : "))
                att_date = input(f"Date (YYYY-MM-DD, défaut {date.today()}) : ").strip()
                if not att_date:
                    att_date = date.today().isoformat()
                status = input("Statut (present / absent / late) : ")
                manager.mark_attendance(sid, att_date, status)
                print("Présence enregistrée.")
            elif choice == "12":
                sid = int(input("ID de l'élève : "))
                records = manager.get_student_attendance(sid)
                if not records:
                    print("Aucune présence enregistrée.")
                for r in records:
                    print(f"- {r['date']} : {r['status']}")
            elif choice == "0":
                print("Au revoir !")
                break
            else:
                print("Option invalide.")
        except (ValueError, sqlite3.Error) as exc:
            print(f"Erreur : {exc}")


if __name__ == "__main__":
    main()
