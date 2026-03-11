from collections import deque, Counter
import time

import utils.transport
import utils.session
class TaskScheduler:
    def __init__(self):
        self.tasks = []
        self.cooldown = 0
        
    def add_tasks(self, task_string, cooldown):
        """Add tasks with cooldown period"""
        self.tasks = list(task_string)
        self.cooldown = cooldown
        
    def min_time(self):
        """Calculate minimum time needed to execute all tasks"""
        if not self.tasks:
            return 0
            
        freq = Counter(self.tasks)
        max_freq = max(freq.values())
        max_count = sum(1 for f in freq.values() if f == max_freq)
        
        # Formula: (max_freq - 1) * (cooldown + 1) + max_count
        time_needed = (max_freq - 1) * (self.cooldown + 1) + max_count
        return max(time_needed, len(self.tasks))
    
    def schedule(self):
        """Generate execution schedule with cooldown"""
        if not self.tasks:
            return []
            
        freq = Counter(self.tasks)
        schedule = []
        cooldown_map = {}
        time_slot = 0
        
        while freq:
            # Find task that can be executed (not in cooldown)
            task_executed = False
            for task in sorted(freq.keys(), key=lambda x: freq[x], reverse=True):
                if task not in cooldown_map or time_slot >= cooldown_map[task]:
                    schedule.append(task)
                    freq[task] -= 1
                    if freq[task] == 0:
                        del freq[task]
                    cooldown_map[task] = time_slot + self.cooldown + 1
                    task_executed = True
                    break
            
            if not task_executed:
                schedule.append('idle')
            
            time_slot += 1
        
        return schedule
    
    def execute_realtime(self):
        """Execute tasks in real-time with delays"""
        schedule = self.schedule()
        print(f"\nExecuting {len(self.tasks)} tasks with cooldown={self.cooldown}...\n")
        
        for i, task in enumerate(schedule):
            if task == 'idle':
                print(f"Time {i}: [IDLE]")
            else:
                print(f"Time {i}: Task {task}")
            time.sleep(0.5)
        
        print(f"\nTotal time: {len(schedule)} units\n")
    
    def multicore_schedule(self, cores):
        """Simulate multi-core execution"""
        if not self.tasks or cores < 1:
            return []
            
        freq = Counter(self.tasks)
        core_schedules = [[] for _ in range(cores)]
        cooldown_maps = [{} for _ in range(cores)]
        time_slot = 0
        
        while freq:
            tasks_executed = 0
            
            for core_id in range(cores):
                if not freq:
                    break
                    
                # Find task for this core
                for task in sorted(freq.keys(), key=lambda x: freq[x], reverse=True):
                    if task not in cooldown_maps[core_id] or time_slot >= cooldown_maps[core_id][task]:
                        core_schedules[core_id].append(task)
                        freq[task] -= 1
                        if freq[task] == 0:
                            del freq[task]
                        cooldown_maps[core_id][task] = time_slot + self.cooldown + 1
                        tasks_executed += 1
                        break
                else:
                    core_schedules[core_id].append('idle')
            
            time_slot += 1
        
        # Equalize lengths
        max_len = max(len(s) for s in core_schedules)
        for schedule in core_schedules:
            while len(schedule) < max_len:
                schedule.append('idle')
        
        return core_schedules

def main():
    print("=== Task Scheduler ===\n")
    
    scheduler = TaskScheduler()
    
    print("Commands:")
    print("  add <tasks> <cooldown>  - Add tasks (e.g., add AAABBC 2)")
    print("  mintime                 - Calculate minimum time")
    print("  schedule                - Show execution schedule")
    print("  execute                 - Execute in real-time")
    print("  multicore <cores>       - Multi-core simulation")
    print("  help                    - Show examples")
    print("  exit                    - Quit\n")
    
    while True:
        try:
            cmd = input("sched> ").strip()
            
            if not cmd:
                continue
            
            parts = cmd.split()
            command = parts[0]
            
            if command == 'exit':
                break
            
            elif command == 'add' and len(parts) >= 3:
                tasks = parts[1]
                cooldown = int(parts[2])
                scheduler.add_tasks(tasks, cooldown)
                print(f"Added {len(tasks)} tasks: {tasks} with cooldown={cooldown}\n")
            
            elif command == 'mintime':
                if not scheduler.tasks:
                    print("No tasks added. Use 'add' command first.\n")
                else:
                    min_t = scheduler.min_time()
                    print(f"Minimum time needed: {min_t} units\n")
            
            elif command == 'schedule':
                if not scheduler.tasks:
                    print("No tasks added. Use 'add' command first.\n")
                else:
                    schedule = scheduler.schedule()
                    print(f"Schedule (length={len(schedule)}):")
                    for i, task in enumerate(schedule):
                        if task == 'idle':
                            print(f"  Time {i}: [IDLE]")
                        else:
                            print(f"  Time {i}: Task {task}")
                    print()
            
            elif command == 'execute':
                if not scheduler.tasks:
                    print("No tasks added. Use 'add' command first.\n")
                else:
                    scheduler.execute_realtime()
            
            elif command == 'multicore' and len(parts) >= 2:
                if not scheduler.tasks:
                    print("No tasks added. Use 'add' command first.\n")
                else:
                    cores = int(parts[1])
                    schedules = scheduler.multicore_schedule(cores)
                    print(f"\nMulti-core schedule ({cores} cores):\n")
                    
                    max_len = max(len(s) for s in schedules)
                    for t in range(max_len):
                        line = f"Time {t}: "
                        for core_id, schedule in enumerate(schedules):
                            if t < len(schedule):
                                task = schedule[t]
                                if task == 'idle':
                                    line += f"Core{core_id}:[IDLE] "
                                else:
                                    line += f"Core{core_id}:{task} "
                        print(line)
                    
                    print(f"\nTotal time: {max_len} units\n")
            
            elif command == 'help':
                print("Examples:")
                print("  add AAABBC 2        - 3 A's, 2 B's, 1 C with cooldown 2")
                print("  add AAAA 2          - 4 A's with cooldown 2")
                print("  mintime             - Calculate minimum time")
                print("  schedule            - Show execution order")
                print("  execute             - Run with 0.5s delays")
                print("  multicore 2         - Simulate 2 cores")
                print("  multicore 4         - Simulate 4 cores\n")
            
            else:
                print("Invalid command. Type 'help' for examples.\n")
                
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}\n")

if __name__ == '__main__':
    main()
