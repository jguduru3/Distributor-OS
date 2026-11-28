import { createContext, useContext } from "react";
import { Role, User } from "../api/client";

/** The signed-in user, provided once by the app shell and read by any feature. */
export const UserCtx = createContext<User | null>(null);
export const useUser = () => useContext(UserCtx)!;
export const can = (u: User, ...roles: Role[]) => roles.includes(u.role);
