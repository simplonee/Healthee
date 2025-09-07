import pandas as pd 
import matplotlib.pyplot as plt
import sqlite3

def calory_track(aten_meals, burnt_calories):
    print("Calories checking...")
    con = sqlite3.connect('eating_health.db')
    cur = con.cursor()

    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {aten_meals}(
            meal_id INTEGER PRIMARY KEY AUTOINCREMENT,
            meal_name TEXT,
            meal_calory REAL  
        )''')
    
    cur.execute(f'''
        CREATE TABLE IF NOT EXISTS {burnt_calories}(
            exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
            meal_id INTEGER,
            exercise_name TEXT,
            burnt_calory REAL
        )''')
    
    while True:
        try:
            calory_all = 0
            while True:
                try:
                    print("--- Eaten Calories ---")
                    meal_name = input("Please enter meal name: ")
                    meal_calory = int(input("Please enter calory value: kcal "))
                    calory_all += meal_calory

                    cur.execute(f"INSERT INTO {aten_meals} (meal_name, meal_calory) VALUES (?, ?)",
                                (meal_name, meal_calory))
                    con.commit()
                    meal_id = cur.lastrowid

                    m_choice = input("Click enetr to add another meal or type 'exercise' for exercises: ")
                    if m_choice == "exercise":
                        break
                except ValueError:
                    print("⚠️ Invalid value!")
                    continue
            
            burnt_calory_all = 0
            while True:
                try:
                    print("--- Burnt Calories ---")
                    exercise_name = input("Please enter exercise name: ")
                    burnt_calory = int(input("Please enter lost calories value: -kcal "))
                    burnt_calory_all += burnt_calory

                    cur.execute(f"INSERT INTO {burnt_calories} (meal_id, exercise_name, burnt_calory) VALUES (?, ?, ?)",
                                (meal_id, exercise_name, burnt_calory))
                    con.commit()

                    c_choice = input("Click enter to continue or 'done' to return: ")
                    if c_choice == "done":
                        break
                except ValueError:
                    print("⚠️ Invalid value!")
                    continue

            calory_left = calory_all - burnt_calory_all
            if calory_left > 0:
                print(f"❌You still have {calory_left} kcal left!")
            elif calory_left < 0:
                print(f"✅You burned {-calory_left} kcal more than you ate!")
            else:
                print("👌 Perfect balance - calories in = calories out!")
            
            chart_choice = input("Click enter for charted data or type 'back' to return: ").lower()

            if chart_choice == "back":
                break
            else:
                try:
                    df_meals = pd.read_sql(f"SELECT * FROM {aten_meals}",con)
                    df_calories = pd.read_sql(f"SELECT * FROM {burnt_calories}", con)

                    if df_meals.empty and df_calories.empty:
                        print("No data for Plot.")
                        continue

                    totals = [df_meals["meal_calory"].sum(), df_calories["burnt_calory"].sum()]
                    labels = ["Aten", "Burnt"]
                    plt.bar(labels, totals)
                    plt.title("Aten kcal vs Lost kcal")
                    plt.show()

                    if not df_calories.empty:
                        lost_cal_category = df_calories.groupby("exercise_name")["burnt_calory"].sum()
                        plt.pie(lost_cal_category, labels=lost_cal_category.index, autopct="%1.1f%%")
                        plt.title(f"Lost Calories Breakdown")
                        plt.show()
                    
                    if not df_calories.empty:
                        starting_cal = df_meals["meal_calory"].sum()
                        df_calories["running_balance"] = starting_cal - df_calories["burnt_calory"].cumsum()
                        plt.plot(df_calories["exercise_name"], df_calories["running_balance"], marker="o")
                        plt.title(f"Calory trend")
                        plt.xlabel("Exercise #")
                        plt.ylabel("Remaining kcal")
                        plt.show()
                    
                    return_back = input("Type 'back' to return: ").lower()
                    if return_back == "back":
                        return
                    else:
                        print("Please enter valid option!")
                
                except Exception as e:
                    print(f"⚠️ Something went wrong: {e}")
        
        except Exception as e:
            print(f"⚠️ Something went wrong: {e}")

def main():
    print("*" * 30)    
    print("😊 Welcome to Healthee")
    print("*" * 30)

    while True:
        try:
            print("- Calory check")
            print("- Exit")
            choise = input("Click enter to continue or type 'exit' to return: ")
            if choise == "":
                calory_track("aten_meals", "burnt_calories")
                
            elif choise == "exit":
                break
        
        except Exception as e:
            print(f"⚠️ Something went wrong: {e}")

if __name__ == '__main__':
    main()