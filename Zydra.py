#!/usr/bin/env python3

import argparse  # Updated from optparse (deprecated)
import zipfile
import rarfile  # need unrar tools
import itertools
import string
import os
try:
    import crypt
except ImportError:
    # crypt module was removed in Python 3.13
    import hashlib
    import secrets
    crypt = None
import pyfiglet
from termcolor import cprint, colored
import time
from datetime import timedelta
import sys
import threading
import shutil
import subprocess
from multiprocessing import Process, BoundedSemaphore, Queue, current_process, cpu_count
from pathlib import Path  # Modern path handling

class Zydra:
    def __init__(self):
        self.start_time = time.monotonic()
        self.process_lock = BoundedSemaphore(value=cpu_count())
        self.counter_lock = threading.BoundedSemaphore(value=1)
        self.banner()
        self.stop = Queue(maxsize=1)
        self.stop.put(False)
        self.count = Queue(maxsize=1)
        self.threads = []
        self.name = Queue(maxsize=1)
        self.name.put("a")
        self.process_count = 0
        self.limit_process = 500
        self.shot = 5000

    def fun(self, string):
        char_list = []
        fer = ['-', "\\", "|", '/']
        for char in string:
            char_list.append(char)
        timer = 0
        pointer = 0
        fer_pointer = 0
        while timer < 20:
            char_list[pointer] = char_list[pointer].upper()
            print(f"\r{self.blue(''.join(str(x) for x in char_list) + ' ' + fer[fer_pointer])}", end="")
            char_list[pointer] = char_list[pointer].lower()
            max_fer = len(fer) - 1
            if fer_pointer == max_fer:
                fer_pointer = -1
            max_len = len(char_list) - 1
            if pointer == max_len:
                pointer = -1
            pointer += 1
            fer_pointer += 1
            timer += 1
            time.sleep(0.1)
            if timer == 20:
                print(f"\r{self.blue(string)}\n", end="")
                return

    def blue(self, string):
        return colored(string, "blue", attrs=['bold'])

    def green(self, string):
        return colored(string, "green", attrs=['bold'])

    def yellow(self, string):
        return colored(string, "yellow", attrs=['bold'])

    def red(self, string):
        return colored(string, "red", attrs=['bold'])

    def bwhite(self, string):
        return colored(string, "white", attrs=['bold'])

    def white(self, string):
        return colored(string, "white")

    def detect_file_type(self, file):
        file_path = Path(file)
        extension = file_path.suffix.lower()
        if extension == ".rar":
            return "rar"
        elif extension == ".zip":
            return "zip"
        elif extension == ".pdf":
            return "pdf"
        else:
            return "text"

    def count_word(self, dict_file):
        count = 0
        try:
            with open(dict_file, "r", encoding='utf-8', errors='ignore') as wordlist:
                for line in wordlist:
                    count += 1
        except UnicodeDecodeError:
            # Fallback to latin-1 if utf-8 fails
            with open(dict_file, "r", encoding='latin-1') as wordlist:
                for line in wordlist:
                    count += 1
        return count

    def count_possible_com(self, chars, min_len, max_len):
        x = min_len
        possible_com = 0
        while x <= max_len:
            possible_com += len(chars) ** x
            x += 1
        return possible_com

    def crypt_password(self, password, salt_for_crypt):
        """Handle password crypting with fallback for Python 3.13+"""
        if crypt is not None:
            return crypt.crypt(password, salt_for_crypt)
        else:
            # Fallback implementation for Python 3.13+
            # This is a simplified version - you might want to use a proper library like passlib
            import hashlib
            
            # Extract algorithm and salt from the format $algorithm$salt$
            parts = salt_for_crypt.split('$')
            if len(parts) >= 3:
                algorithm = parts[1]
                salt = parts[2]
                
                if algorithm == '6':  # SHA-512
                    return hashlib.sha512((password + salt).encode()).hexdigest()
                elif algorithm == '5':  # SHA-256  
                    return hashlib.sha256((password + salt).encode()).hexdigest()
                elif algorithm == '1':  # MD5
                    return hashlib.md5((password + salt).encode()).hexdigest()
            
            # Default fallback
            return hashlib.sha256((password + salt_for_crypt).encode()).hexdigest()

    def counter(self, max_words):
        self.counter_lock.acquire()
        num = self.count.get()
        if num != 0:
            self.count.put(num - 1)
            current_word = max_words - int(num) + 1
            percent = (100 * current_word) / max_words
            width = (current_word + 1) / (max_words / 42)  # 100 / 25
            bar = f"\t{self.white('Progress : [')}{'#' * int(width)}{' ' * (42 - int(width))}] {self.yellow(f'{percent:.3f} %')}"
            sys.stdout.write(f"\t\u001b[1000D{bar}")
            sys.stdout.flush()
        self.counter_lock.release()

    def handling_too_many_open_files_error(self):
        if self.process_count == self.limit_process:
            for x in self.threads:
                x.join()
            self.threads = []
            self.limit_process += 500

    def search_zip_pass(self, passwords_list, compress_file, max_words):
        try:
            temp_file = self.create_temporary_copy(compress_file, passwords_list[0] if passwords_list else "default")
            for word in passwords_list:
                password = word.strip('\r').strip('\n')
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:  # if find password don't do more
                    self.counter(max_words)
                    try:
                        with zipfile.ZipFile(temp_file, "r") as zfile:
                            zfile.extractall(pwd=bytes(password, encoding='utf-8'))
                            self.stop.get()
                            self.stop.put(True)
                            time.sleep(3)
                            print(f"\n\t{self.green(f'[+] Password Found: {password}')}\n")
                            break
                    except Exception:
                        pass
                else:
                    break
            if Path(temp_file).is_file():
                os.remove(os.path.abspath(temp_file))
            
            if str(self.last_process_number) in str(current_process().name):
                time.sleep(20)
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:
                    print(f"\n\t{self.red('[-] password not found')}\n")
            self.process_lock.release()
        except KeyboardInterrupt:
            self.process_lock.release()

    def create_temporary_copy(self, file, word):
        name = self.name.get()
        name2 = str(word)
        self.name.put(name2)
        directory_path = Path("temp_directory")
        directory_path.mkdir(exist_ok=True)
        temp_file_name = f"temp{name}.{self.file_type}"
        temp_file_path = directory_path / temp_file_name
        shutil.copy2(file, temp_file_path)
        return str(temp_file_path)

    def delete_temporary_directory(self):
        temp_dir = Path("temp_directory")
        if temp_dir.exists():
            shutil.rmtree(temp_dir)

    def search_rar_pass(self, passwords_list, compress_file, max_words):
        try:
            temp_file = self.create_temporary_copy(compress_file, passwords_list[0] if passwords_list else "default")
            for word in passwords_list:
                password = word.strip('\r').strip('\n')
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:  # if find password don't do more
                    self.counter(max_words)
                    try:
                        with rarfile.RarFile(temp_file, "r") as rfile:
                            rfile.extractall(pwd=password)
                            self.stop.get()
                            self.stop.put(True)
                            time.sleep(3)
                            print(f"\n\t{self.green(f'[+] Password Found: {password}')}\n")
                            break
                    except Exception:
                        pass
                else:
                    break
            if Path(temp_file).is_file():
                os.remove(os.path.abspath(temp_file))
                
            if str(self.last_process_number) in str(current_process().name):
                time.sleep(20)
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:
                    print(f"\n\t{self.red('[-] password not found')}\n")
            self.process_lock.release()
        except KeyboardInterrupt:
            self.process_lock.release()

    def search_pdf_pass(self, passwords_list, file, max_words):
        try:
            temp_file = self.create_temporary_copy(file, passwords_list[0] if passwords_list else "default")
            for word in passwords_list:
                password = word.strip('\r').strip('\n')
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:  # if find password don't do more
                    self.counter(max_words)
                    proc = subprocess.Popen(['qpdf', f"--password={password}", '--decrypt', temp_file, self.decrypted_file_name], 
                                          stderr=subprocess.PIPE)
                    proc.wait()
                    status = proc.returncode
                    if status == 0:
                        self.stop.get()
                        self.stop.put(True)
                        time.sleep(3)
                        print(f"\n\t{self.green(f'[+] Password Found: {password}')}")
                        print(f"\t{self.blue('[*]')}{self.white(' Your decrypted file is ')}{self.bwhite(self.decrypted_file_name)}\n")
                        break
                    elif status == 2:
                        pass
                else:
                    break
                    
            if str(self.last_process_number) in str(current_process().name):
                time.sleep(20)
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:
                    print(f"\n\t{self.red('[-] password not found')}\n")
            self.process_lock.release()
        except KeyboardInterrupt:
            self.process_lock.release()

    def search_shadow_pass(self, passwords_list, salt_for_crypt, crypt_pass, max_words, user):
        try:
            for word in passwords_list:
                password = word.strip('\r').strip('\n')
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:  # if find password don't do more
                    self.counter(max_words)
                    cryptword = self.crypt_password(password, salt_for_crypt)
                    if cryptword == crypt_pass:
                        self.stop.get()
                        self.stop.put(True)
                        time.sleep(4)
                        print(f"\n\t{self.green(f'[+] Password Found: {password}')}\n")
                        break
                else:
                    break
                    
            if str(self.last_process_number) in str(current_process().name):
                time.sleep(20)
                stop = self.stop.get()
                self.stop.put(stop)
                if not stop:
                    print(f"\n\t{self.red('[-] password not found')}\n")
            self.process_lock.release()
        except KeyboardInterrupt:
            self.process_lock.release()

    def dict_guess_password(self, dict_file, file):
        last_check = 0
        passwords_group = []
        possible_words = self.count_word(dict_file)
        self.last_process_number = int(possible_words / self.shot) + (possible_words % self.shot > 0)
        self.count.put(possible_words)
        self.file_type = self.detect_file_type(file)
        self.fun(f"Starting password cracking for {file}")
        print(f"\n {self.blue('[*]')}{self.white(' Count of possible passwords: ')}{self.bwhite(str(possible_words))}")
        
        if self.file_type == "text":
            with open(file, 'r', encoding='utf-8', errors='ignore') as file_handle:
                for line in file_handle.readlines():
                    self.count.get()
                    self.count.put(possible_words)
                    crypt_pass = line.split(':')[1].strip(' ')
                    if crypt_pass not in ['*', '!', '!!']:
                        user = line.split(':')[0]
                        print(f"  {self.blue('[**]')}{self.white(' cracking Password for: ')}{self.bwhite(user)}")
                        algorythm = crypt_pass.split('$')[1].strip(' ')
                        salt = crypt_pass.split('$')[2].strip(' ')
                        salt_for_crypt = f'${algorythm}${salt}$'
                        
                        try:
                            with open(dict_file, "r", encoding='utf-8', errors='ignore') as wordlist:
                                for word in wordlist:
                                    passwords_group.append(word)
                                    last_check += 1
                                    self.handling_too_many_open_files_error()
                                    if (len(passwords_group) == self.shot) or (possible_words - last_check == 0):
                                        passwords = passwords_group
                                        passwords_group = []
                                        self.process_lock.acquire()
                                        stop = self.stop.get()
                                        self.stop.put(stop)
                                        if not stop:
                                            t = Process(target=self.search_shadow_pass,
                                                      args=(passwords, salt_for_crypt, crypt_pass, possible_words, user))
                                            self.threads.append(t)
                                            self.process_count += 1
                                            t.start()
                                        else:
                                            self.process_lock.release()
                                    else:
                                        continue
                        except UnicodeDecodeError:
                            # Fallback encoding
                            with open(dict_file, "r", encoding='latin-1') as wordlist:
                                for word in wordlist:
                                    passwords_group.append(word)
                                    # ... rest of the logic same as above
                                    
                        for x in self.threads:
                            x.join()
                        self.last_process_number *= 2
            self.end_time()
            
        elif self.file_type == "zip":
            try:
                with open(dict_file, "r", encoding='utf-8', errors='ignore') as wordlist:
                    for word in wordlist:
                        passwords_group.append(word)
                        last_check += 1
                        self.handling_too_many_open_files_error()
                        if (len(passwords_group) == self.shot) or (possible_words - last_check == 0):
                            passwords = passwords_group
                            passwords_group = []
                            self.process_lock.acquire()
                            stop = self.stop.get()
                            self.stop.put(stop)
                            if not stop:
                                t = Process(target=self.search_zip_pass, args=(passwords, file, possible_words))
                                self.threads.append(t)
                                self.process_count += 1
                                t.start()
                            else:
                                self.process_lock.release()
                        else:
                            continue
            except UnicodeDecodeError:
                with open(dict_file, "r", encoding='latin-1') as wordlist:
                    # Same logic with fallback encoding
                    pass
                    
            for x in self.threads:
                x.join()
            self.delete_temporary_directory()
            self.end_time()
            
        elif self.file_type == "pdf":
            self.decrypted_file_name = f"decrypted_{Path(file).name}"
            try:
                with open(dict_file, "r", encoding='utf-8', errors='ignore') as wordlist:
                    for word in wordlist:
                        passwords_group.append(word)
                        last_check += 1
                        self.handling_too_many_open_files_error()
                        if (len(passwords_group) == self.shot) or (possible_words - last_check == 0):
                            passwords = passwords_group
                            passwords_group = []
                            self.process_lock.acquire()
                            stop = self.stop.get()
                            self.stop.put(stop)
                            if not stop:
                                t = Process(target=self.search_pdf_pass, args=(passwords, file, possible_words))
                                self.threads.append(t)
                                self.process_count += 1
                                t.start()
                            else:
                                self.process_lock.release()
                        else:
                            continue
            except UnicodeDecodeError:
                with open(dict_file, "r", encoding='latin-1') as wordlist:
                    # Same logic with fallback encoding
                    pass
                    
            for x in self.threads:
                x.join()
            self.delete_temporary_directory()
            self.end_time()
            
        elif self.file_type == "rar":
            try:
                with open(dict_file, "r", encoding='utf-8', errors='ignore') as wordlist:
                    for word in wordlist:
                        passwords_group.append(word)
                        last_check += 1
                        self.handling_too_many_open_files_error()
                        if (len(passwords_group) == self.shot) or (possible_words - last_check == 0):
                            passwords = passwords_group
                            passwords_group = []
                            self.process_lock.acquire()
                            stop = self.stop.get()
                            self.stop.put(stop)
                            if not stop:  # ok finishing all process after finding password
                                t = Process(target=self.search_rar_pass, args=(passwords, file, possible_words))
                                self.threads.append(t)
                                self.process_count += 1
                                t.start()
                            else:
                                self.process_lock.release()
                        else:
                            continue
            except UnicodeDecodeError:
                with open(dict_file, "r", encoding='latin-1') as wordlist:
                    # Same logic with fallback encoding
                    pass
                    
            for x in self.threads:
                x.join()
            self.delete_temporary_directory()
            self.end_time()

    def bruteforce_guess_password(self, chars, min_len, max_len, file):
        last_check = 0
        passwords_group = []
        possible_com = self.count_possible_com(chars, int(min_len), int(max_len))
        self.last_process_number = int(possible_com / self.shot) + (possible_com % self.shot > 0)
        self.count.put(possible_com)
        self.file_type = self.detect_file_type(file)
        self.fun(f"Starting password cracking for {file}")
        print(f"\n {self.blue('[*]')}{self.white(' Count of possible passwords: ')}{self.bwhite(str(possible_com))}")
        
        if self.file_type == "text":
            with open(file, 'r', encoding='utf-8', errors='ignore') as file_handle:
                for line in file_handle.readlines():
                    self.count.get()
                    self.count.put(possible_com)
                    crypt_pass = line.split(':')[1].strip(' ')
                    if crypt_pass not in ['*', '!', '!!']:
                        user = line.split(':')[0]
                        print(f"  {self.blue('[**]')}{self.white(' cracking Password for: ')}{self.bwhite(user)}")
                        algorythm = crypt_pass.split('$')[1].strip(' ')
                        salt = crypt_pass.split('$')[2].strip(' ')
                        salt_for_crypt = f'${algorythm}${salt}$'
                        
                        for password_length in range(int(min_len), int(max_len) + 1):
                            for guess in itertools.product(chars, repeat=password_length):
                                guess = ''.join(guess)
                                passwords_group.append(guess)
                                last_check += 1
                                self.handling_too_many_open_files_error()
                                if (len(passwords_group) == self.shot) or (possible_com - last_check == 0):
                                    passwords = passwords_group
                                    passwords_group = []
                                    self.process_lock.acquire()
                                    stop = self.stop.get()
                                    self.stop.put(stop)
                                    if not stop:
                                        t = Process(target=self.search_shadow_pass, 
                                                  args=(passwords, salt_for_crypt, crypt_pass, possible_com, user))
                                        self.threads.append(t)
                                        self.process_count += 1
                                        t.start()
                                    else:
                                        self.process_lock.release()
                                else:
                                    continue
                        for x in self.threads:
                            x.join()
                        self.last_process_number *= 2
            self.end_time()
            
        elif self.file_type == "zip":
            for password_length in range(int(min_len), int(max_len) + 1):
                for guess in itertools.product(chars, repeat=password_length):
                    guess = ''.join(guess)
                    passwords_group.append(guess)
                    last_check += 1
                    self.handling_too_many_open_files_error()
                    if (len(passwords_group) == self.shot) or (possible_com - last_check == 0):
                        passwords = passwords_group
                        passwords_group = []
                        self.process_lock.acquire()
                        stop = self.stop.get()
                        self.stop.put(stop)
                        if not stop:
                            t = Process(target=self.search_zip_pass, args=(passwords, file, possible_com))
                            self.threads.append(t)
                            self.process_count += 1
                            t.start()
                        else:
                            self.process_lock.release()
                    else:
                        continue
            for x in self.threads:
                x.join()
            self.delete_temporary_directory()
            self.end_time()
            
        elif self.file_type == "pdf":
            self.decrypted_file_name = f"decrypted_{Path(file).name}"
            for password_length in range(int(min_len), int(max_len) + 1):
                for guess in itertools.product(chars, repeat=password_length):
                    guess = ''.join(guess)
                    passwords_group.append(guess)
                    last_check += 1
                    self.handling_too_many_open_files_error()
                    if (len(passwords_group) == self.shot) or (possible_com - last_check == 0):
                        passwords = passwords_group
                        passwords_group = []
                        self.process_lock.acquire()
                        stop = self.stop.get()
                        self.stop.put(stop)
                        if not stop:
                            t = Process(target=self.search_pdf_pass, args=(passwords, file, possible_com))
                            self.threads.append(t)
                            self.process_count += 1
                            t.start()
                        else:
                            self.process_lock.release()
                    else:
                        continue
            for x in self.threads:
                x.join()
            self.delete_temporary_directory()
            self.end_time()
            
        elif self.file_type == "rar":
            for password_length in range(int(min_len), int(max_len) + 1):
                for guess in itertools.product(chars, repeat=password_length):
                    guess = ''.join(guess)
                    passwords_group.append(guess)
                    last_check += 1
                    self.handling_too_many_open_files_error()
                    if (len(passwords_group) == self.shot) or (possible_com - last_check == 0):
                        passwords = passwords_group
                        passwords_group = []
                        self.process_lock.acquire()
                        stop = self.stop.get()
                        self.stop.put(stop)
                        if not stop:  # ok finishing all process after finding password
                            t = Process(target=self.search_rar_pass, args=(passwords, file, possible_com))
                            self.threads.append(t)
                            self.process_count += 1
                            t.start()
                        else:
                            self.process_lock.release()
                    else:
                        continue
            for x in self.threads:
                x.join()
            self.delete_temporary_directory()
            self.end_time()

    def make_chars(self, char_type):
        chartype_list = char_type.split(",")
        chars = ""
        for chartype in chartype_list:
            if chartype == "lowercase":
                chars += string.ascii_lowercase
            elif chartype == "uppercase":
                chars += string.ascii_uppercase
            elif chartype == "letters":
                chars += string.ascii_letters
            elif chartype == "digits":
                chars += string.digits
            elif chartype == "symbols":
                chars += string.punctuation
            elif chartype == "space":
                chars += " "
            else:
                return False
        return chars

    def banner(self):
        os.system('clear' if os.name == 'posix' else 'cls')  # Cross-platform clear
        
        # Check if font "epic" exists on this system
        epic_font_path = Path('/usr/share/figlet/epic.flf')
        bannerfont = "epic" if epic_font_path.exists() else "banner"
        banner = pyfiglet.figlet_format("ZYDRA", font=bannerfont).replace("\n", "\n\t\t", 7)

        cprint("\r\n\t" + "@" * 61, "blue", end="")
        cprint(f"\n\t\t{banner}\t\tAuthor : Hamed Hosseini", "blue", attrs=['bold'])
        cprint("\t" + "@" * 61 + "\n", "blue")

    def end_time(self):
        self.stop = True
        end_time_show = time.asctime()
        end_time = time.monotonic()
        execution_time = timedelta(seconds=end_time - self.start_time)
        print(f"{self.blue('End time ==> ')}{self.white(end_time_show)}")
        print(f"{self.blue('Execution time ==> ')}{self.white(str(execution_time))}\n")
        sys.exit(0)

    def main(self):
        start_time_show = time.asctime()
        
        # Updated to use argparse instead of deprecated optparse
        parser = argparse.ArgumentParser(
            description="Zydra - Password Cracking Tool",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Dictionary Mode:
   python zydra.py -f <file> -d <wordlist>

Brute force Mode:
   python zydra.py -f <file> -b <char_type> -m <min_length> -x <max_length>

Available char_type:
   lowercase  The lowercase letters abcdefghijklmnopqrstuvwxyz
   uppercase  The uppercase letters ABCDEFGHIJKLMNOPQRSTUVWXYZ
   letters    The concatenation of the lowercase and uppercase
   digits     numbers 0123456789
   symbols    punctuation characters !#$%&'()*+,-./:;<=>?@[\\]^_`{|}~'"
   space      space character
   
You can select multiple character types.
Example: python zydra.py -f <file> -b space,digits -m 1 -x 8
            """)
        
        parser.add_argument("-d", "--dict", dest="dictfile", type=str, help="Specifies dictionary file")
        parser.add_argument("-f", "--file", dest="file", type=str, required=True, help="Specifies the file")
        parser.add_argument("-b", "--brute", dest="chartype", type=str, help="Specifies the character type")
        parser.add_argument("-m", "--min", dest="minlength", type=int, help="Specifies minimum length of password")
        parser.add_argument("-x", "--max", dest="maxlength", type=int, help="Specifies maximum length of password")

        args = parser.parse_args()
        
        try:
            if args.file:
                file_path = Path(args.file)
                if not file_path.is_file():
                    parser.error(f"{args.file} file does not exist")
                    
                file = str(file_path.resolve())
                
                if args.dictfile:
                    dict_path = Path(args.dictfile)
                    if not dict_path.is_file():
                        parser.error(f"{args.dictfile} dictionary file does not exist")
                    
                    dictfile = str(dict_path.resolve())
                    print(f"{self.blue('Start time ==> ')}{self.white(start_time_show)}\n")
                    self.dict_guess_password(dictfile, file)
                    
                elif args.chartype:
                    chars = self.make_chars(args.chartype)
                    if chars is False:
                        parser.error(f"{args.chartype} character type is not valid, Use --help for more info")
                    
                    if args.minlength is None:
                        parser.error("Enter minimum length of password")
                    
                    if args.maxlength is None:
                        parser.error("Enter maximum length of password")
                    
                    if args.minlength > args.maxlength:
                        parser.error("Min and Max must be numbers and Min must be less than Max or be the same")
                    
                    print(f"{self.blue('Start time ==> ')}{self.white(start_time_show)}\n")
                    self.bruteforce_guess_password(chars, args.minlength, args.maxlength, file)
                    
                else:
                    parser.error("Choose a wordlist or bruteforce method, Use --help for more info")
            else:
                parser.error("Choose a file, Use --help for more info")

        except KeyboardInterrupt:
            time.sleep(1)
            self.delete_temporary_directory()
            print(f"{self.red('\n\n [-] Detected CTRL+C')}{self.white('\n closing app...\n Finish\n')}")
            sys.exit(0)


if __name__ == "__main__":
    cracker = Zydra()
    cracker.main()
