code = """
    function Profile({ firstName, lastName }) {
        const [fullName, setFullName] = useState("");

        useEffect(() => {
            setFullName(firstName + " " + lastName);
        }, [firstName, lastName]);

        return <div>{fullName}</div>;
    }
"""